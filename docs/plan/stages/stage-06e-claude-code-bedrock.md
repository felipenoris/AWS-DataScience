# Stage 6e — Claude Code on Bedrock, inside the remote IDE

| | |
|---|---|
| **Status** | **In progress since 2026-09-11.** **Done in AWS:** step 2 (the form, by console — verification (i) closed), **7.5a** (the account's retention mode set to `none` at 22:31 UTC, with the scoped set still available under it), **step 3** (`sandbox/bedrock/` applied — one policy, one attachment, re-plan `No changes`) **step 4** (`vpc-egress-v0.14.1` applied 2026-09-12 for `2 to add, 0 to change, 0 to destroy`, the two endpoints always-on rather than an optional group — decision 12, and the image's bypass list refreshed 50 → 52 entries) and **step 5** (`default-v0.3.0` built and pushed 2026-09-12, registered as image version 3 against `sha256:bd78c976…` and attached to the domain on both app types). **Closed without a session:** 9.1, 9.4 (`EXC-07`, `INV-18`) and the runbook, 9.6. **Step 6 ran on 2026-09-12 and answered**: a session replied from inside a space, on **Haiku 4.5**, as the project role, through `vpce-0171b785…`, with the proxy log carrying no Bedrock and no Anthropic name under a negative control. Getting there cost four measurements nobody had: the Control Tower Region ceiling refuses a cross-Region profile until `bedrock:InvokeModel*` is exempted, because authorization is evaluated **per destination Region**; what enables a model is the **agreement**, not the form; the retention mode is **per Region** and is declared in one of the three a prompt is processed in; and **`claude-opus-5` and `claude-sonnet-5` are refused by AWS for this account**, for every principal including `AdministratorAccess`, while the 4.5 generation answers. **Closed since**: the scoped set is decision **14**'s 4.5 generation, the Region exemption has its compensating deny (decision **15**, applied and exercised), and `mode: none` is declared in **all 17 enabled Regions** (decision **16**). **7.5 is applied too** (2026-09-12): the mode ceiling and the retaining-model deny, with the condition key proven published by a throwaway document on `Policy Test` before the root document was touched. **`default-v0.4.0` delivered the new pins the same day** — built and pushed by the user, registered as image version 4 against `sha256:ba1b395e…` and re-attached on both app types, re-plan `No changes`. **What remains**: 8.3 and 6.4's token volume, whose window the user took out of `promotion.md` §N.9's day 3 on 2026-11-22 and left to a later sitting, §N.6 item 7's, SB1 in §N.12.1; the battery's rows for 7.5 and decision 15 ran on 2026-10-17, every one as expected ([the log](../../log/log-stage-06e-claude-code-bedrock.md)). Decision **6**'s acts are the user's (8.3); decisions **11 and 13** were taken by the user on 2026-11-22. Written 2026-09-11 against the vendor documentation and eight read-only measurements taken the same day in `Sandbox` (step 0). The stage exists because [6d](stage-06d-unified-studio-remainder.md) step 7 opened the remote IDE and the user installed the *Claude Code for VS Code* extension in it, whose first act was `api.anthropic.com` — refused by the compute plane, `403 TCP_DENIED` × 17 ([`remote-ide.md`](../runbooks/remote-ide.md) §N). This stage replaces that refused call with a call to Amazon Bedrock inside the estate's own perimeter. **Settled by the user the same day, before execution**: the assistant runs **in the space** (a laptop's VS Code over a remote session is the same answer, measured); the model-access form is submitted in **`Sandbox` alone**; `availableModels` **locks** the picker; the retention denies go in **`awsds-org-scp-baseline.json`**; model invocation logging **stays off and the question moves to [Stage 11](stage-11-dlp.md) step 5.6**, written there rather than only here (Lesson 34). The scoped set is **Opus 5, Sonnet 5 and Haiku 4.5**, with **Haiku pinned for background work** — which caught a defect in this file's first draft: a session that sets `ANTHROPIC_MODEL` runs session titles on the primary model, so the draft would have billed them at the Opus rate (5.3) **Decision 6 taken on a card on 2026-11-17 at 23:45 UTC** (the open-decisions review, PR #317): the budget's notification at 50, 80 and 100% of D12's ceiling with Cost Anomaly Detection beside it, the user's acts in Management (8.3). **Decision 17's steps 2 and 3 ran on 2026-11-22**: the user accepted the three 5.5 agreements, `AVAILABLE` in the three routed Regions by 02:14 UTC; `identity/org-policies` was applied at 02:37:30 from PR #108's branch, with the 5.5 six in decision 15's `NotResource` and Fable 5.2's three ARNs in 7.5's deny; and AWS refused one invocation per model to this account (`EXC-08`). The grant was not applied, the 4.5 set stays, and step 1 was reverted at 03:23:52 on the user's word, the six 5.5 ARNs out of the SCP and Fable 5.2's deny kept; the gate's refusal writes no CloudTrail event (`SUP-427`). **Owed**: Sonnet 4.5's successor before 2027-01-08, when `BS-8` fails, the model's end of life being 2027-04-08. |
| **Prerequisites** | [6d](stage-06d-unified-studio-remainder.md) step 2 (the house image is selectable; `default-v0.2.0` carries the proxy environment) and step 7 (the remote session works, and [`remote-ide.md`](../runbooks/remote-ide.md) says how). [6c](stage-06c-networking-hub.md) pass 5 for the proxy and the generated `NO_PROXY`. Nothing here waits on a vend |
| **Consumes** | [D1](../decisions/D01-region.md) (the region is a variable — step 7.3 records the exception this stage buys), [D11](../decisions/D11-lab-lifecycle.md), [D13](../decisions/D13-lake-formation-enforcement.md), [D17](../decisions/D17-interactive-vs-runtime.md), [D26](../decisions/D26-unified-studio.md), [D38](../decisions/D38-single-egress-hub.md). Principle 2 rules out one of the vendor's five credential options before the stage starts (step 5.1) |
| **Proves** | The first **Bedrock invocation** in this estate. `docs/PRICING.md` §5 has carried the Claude token rates as a named gap since 2026-08-21 — *"price the specific model against the inference profile before leaning on it"* — and step 0.4 closes it. `docs/SMUS.md`'s six `AmazonBedrock*` blueprints stay unexercised: this is a different consumer of the same service |

*Read with [`remote-ide.md`](../runbooks/remote-ide.md) (the channel this runs inside),
[`dev-env.md`](../runbooks/dev-env.md) (the image that delivers the configuration) and
[`docs/NETWORK.md`](../../NETWORK.md) (what a space reaches).*

---

**Objective:** a data scientist working in a Sandbox space asks a coding assistant a question about the
code in front of them, the model answers, and **no byte of the question leaves AWS, is written to durable
storage anywhere, or becomes readable by anyone outside the institution**. The last clause is the
requirement; the rest is plumbing.

The objective this serves is `objectives.md`'s *"use of IA models built in SageMaker Unified Studio"*,
read narrowly. That bullet names the portal's own Bedrock surface, which this stage does not touch. What
it does is open the **Bedrock plane** — the account's first invocation, its first model-access form, its
first inference-profile pin and its first token bill — so that when the portal's blueprints are
exercised they arrive at a perimeter that already exists.

## Who executes each action

| Marker | Meaning |
|---|---|
| **[Claude]** | repository edits and read-only AWS calls — done without asking |
| **[Claude⚡]** | `terraform apply` or any AWS write — run only after the user authorizes that specific action in chat |
| **[user]** | the console, the space's terminal, the VS Code window — the parts no AWS API performs |
| **[Claude reads, user decides]** | a measurement Claude takes and a choice only the user can make, in the same sitting |

## Step numbers are identifiers, not an order

Step 2 (the form) gates every invocation and can be done first, alone, in five minutes. Steps 3, 4 and 7
are independent of each other and all three precede step 6, which is the only step that sends a prompt.
Step 8 is the close.

**Step 5 is the exception, and it became one on 2026-09-12.** Its repository half can be written at any
time and was. Its delivery cannot: 4.1 made the two Bedrock endpoints always-on, so the generated
`NO_PROXY` grew by two names, and the literal the image carries can only be refreshed from a slice that
is **up** — eight of that list's entries are not derivable from a service token. The order is therefore
fixed at one point and nowhere else. 4.2, 4.3 and 5.4 were walked in that order on 2026-09-12, which
leaves 6:

    4.2 make up  →  4.3 terraform output -raw no_proxy  →  5.4 build default-v0.3.0  →  6

---

## 0. What is already measured

Read 2026-09-11 by Claude, all read-only, from `awsds-infra-sandbox-1` (account **Sandbox**, permission
set **InfrastructureAccess**). These are the stage's starting facts; nothing below re-derives them.

- **0.1 — Opus 5 is in the catalogue in `us-west-2`, and it is inference-profile only.**
  `get-foundation-model --model-identifier anthropic.claude-opus-5` returns `modelLifecycle.status
  ACTIVE`, `startOfLifeTime 2026-07-23`, `inputModalities [TEXT, IMAGE]`, `responseStreamingSupported
  true` and `inferenceTypesSupported ["INFERENCE_PROFILE"]`. The bare model id is therefore **not
  invocable**: a request must name a profile.
- **0.2 — Two profiles exist and both are `ACTIVE` in this account.** `us.anthropic.claude-opus-5` —
  *"Routes requests to Anthropic Claude Opus 5 in us-east-1, us-east-2 and us-west-2"*, three model ARNs
  — and `global.anthropic.claude-opus-5`. Neither is single-region, and no single-region option exists
  for this model. Step 7.3 is where that becomes a written exception rather than an omission.
  **Re-read 2026-09-11 across the scoped set**: Sonnet 5 and Haiku 4.5 are `INFERENCE_PROFILE` only
  too, and `get-inference-profile` returns `ACTIVE`, `SYSTEM_DEFINED` and the **same three model
  ARNs — us-east-1, us-east-2, us-west-2** — for all three `us.` profiles. 7.3's residency
  qualification is the set's, not Opus 5's.
- **0.3 — The model-access form has never been submitted here.**
  `get-use-case-for-model-access` → `ResourceNotFoundException: You have not filled out the request form.
  Fill out the form before getting access.` That is step 2's before-reading.
- **0.4 — The token rates, measured.** `docs/PRICING.md` §5 read the wrong offer file: the modern Claude
  models are not in `AmazonBedrock`, they are in **`AmazonBedrockFoundationModels`**, one `servicename`
  per model (`Claude Opus 5 (Amazon Bedrock Edition)`). From
  `AmazonBedrockFoundationModels/current/us-west-2/index.json`, published `2026-09-11T12:44:10Z`, per
  **1M tokens**:

  | Dimension | `us.` (standard) | `global.` (standard) |
  |---|---|---|
  | Input | 5.50 | 5.00 |
  | Output | 27.50 | 25.00 |
  | Cache read | 0.55 | 0.50 |
  | Cache write, 5-minute TTL | 6.875 | 6.25 |
  | Cache write, 1-hour TTL | 11.00 | 10.00 |

  The narrower routing costs **10%**. A batch tier exists on the `global.` profile (2.50 / 12.50) and no
  interactive assistant can use it. Sonnet 5 and Haiku 4.5 were read from the same file on the same day
  and are in step 8.1's table, beside the Sonnet 4.5 rate that decides how much 5.3's pin is worth.
  **Confirmed 2026-09-11 against a second source**: `list-foundation-model-agreement-offers` carries
  a rate card per model, and every figure matches. It also corrects one clause above — a batch tier
  exists on the **`us.` profile as well** (Opus 5 `2.75 / 13.75`), and an interactive assistant can
  use neither.
- **0.5 — Model invocation logging is off.** `get-model-invocation-logging-configuration` returns
  nothing, which is the documented shape of *no configuration*. Step 7.4 decides whether it stays off.
- **0.6 — No policy in this organization denies Bedrock.** `POLICIES.md` carries no `bedrock:` action in
  any of the ten documents; `DenyUserCompute` reaches the `Data` and `Identity` OUs and names SageMaker,
  Glue, EC2, Athena, Lambda and ECS, never Bedrock. The `Interactive` OU permits the call today.
- **0.7 — The D13 boundary permits it too.** `awsds-sandbox-project-boundary`'s ceiling is
  `Allow * on *`; its denies are `s3:*` on the Lake Formation-registered prefixes, `kms:*` on the lake
  data key except via S3, and the `sagemaker-denies` module's statements. Nothing there reaches
  `bedrock:`. A boundary grants nothing, so step 3 is still a real question.
- **0.8 — `bedrock-runtime.us-west-2.amazonaws.com` is already reachable from a space, by the wrong
  door.** The compute plane's allow-list opens with `.amazonaws.com`, so the name is permitted through
  Squid; the image's `NO_PROXY` literal (50 entries on this date, `gitlab/awsds/dev-env/dev-env/Dockerfile`) carries
  no Bedrock name, and the proxy sits in `VPC-Networking` where no Sandbox endpoint answers. A call
  made before 4.3
  would therefore succeed as a **public** call carrying neither `aws:SourceVpc` nor `aws:SourceVpce` —
  the same shape 6d found on `aws-language-servers.us-east-1.amazonaws.com`. Step 4 is about that and
  nothing else.
- **0.9 — `get-foundation-model-availability` reads permissive with no form submitted.** All three
  scoped models return `authorizationStatus AUTHORIZED`, `entitlementAvailability AVAILABLE` and
  `regionAvailability AVAILABLE`, with `agreementAvailability.status NOT_AVAILABLE`, while 0.3 holds.
  It is not the instrument for 2.3, and a later reader meeting it should not take it for access.
  **Read three times across two state changes** — before, after the retention mode went to `none`, and
  after the form was submitted — and identical every time.

  **`NOT_AVAILABLE` was read as *no agreement is needed* and it means *no agreement has been
  created*** (corrected 2026-09-12). `list-foundation-model-agreement-offers` returns a live offer for
  every one of the three — a rate card, a legal document and a support term — and
  `create-foundation-model-agreement` against its token is **the act that enables a model**. Nothing
  in 0.9's four fields moves when it is done except that one status, which is why the omission
  survived three readings. This also inverts the reading's own conclusion: the permissiveness was not
  the instrument being useless, it was the instrument answering a different question.

---

## To execute

### 1. Where the assistant runs — the space

**Action:** pick the machine the `claude` process runs on. **Why:** it decides the principal, the
network path, the perimeter and the blast radius, and every later step reads differently on each side.
**Explanation:** the extension bundles its own copy of the CLI and spawns it; in a Remote-SSH session the
extension installs on the **remote** side, so *"install Claude Code"* means a different thing depending
on which of `remote-ide.md` §E's two surfaces the install happened in.

**Taken 2026-09-11 by the user: the space.** The user also named *VS Code on the laptop, attached to the
space over a remote session* — **that is the same answer, not a second one**, and the estate has already
measured it rather than inferred it. The extension the user installed on 2026-09-11 was installed into
the remote session, and its first outbound call reached `api.anthropic.com` **from the space's own
address**, which is why the proxy refused it (`remote-ide.md` §N). The `claude` process runs where the
workspace is either way. What the laptop keeps is the editor, the keyboard and one setting that has no
remote half (step 5.5).

| | The space | The laptop |
|---|---|---|
| principal | the project role, `datazone_usr_role_<project>_<env>` | the persona, `awsds-scientist-sandbox` |
| credential | ambient, vended by the container | SSO, cached by the profile |
| network | the compute plane, and a VPC endpoint if step 4 builds one | the client plane, `open`, through the proxy |
| what the model can read | the space's filesystem and whatever the project role reaches — the lake included, through Lake Formation | the laptop's checkout |
| what a prompt can contain | governed data | whatever the laptop already holds |

The reason for the choice: the work is there, the perimeter is there, and an assistant running on the
laptop moves the interesting half of the problem outside every control this estate has. **An assistant on
the laptop is a separate question with a separate answer**, and nothing below is written for it.

### 2. Submit the model-access form

**Action:** submit the Bedrock use-case form once, in the account that will invoke.
**Why:** step 0.3 measured that it has never been submitted, and Anthropic models refuse the first
invocation without it. **Explanation:** the vendor calls this *"submit use case details"* and it is not
an approval queue — **access is granted immediately after submission**. Nobody reviews the answer before
the model works; the answer is a declaration on the record, which is why it is worth writing carefully
rather than quickly.

**This step does not enable a model, and this plan read it as though it did** (corrected 2026-09-12).
With the form submitted and readable in all three routed Regions, every availability field green and
the account's retention mode set, an invocation was still refused. What enables a model is the
**agreement** — `create-foundation-model-agreement`, per model, per account
([`claude-code-sagemaker.md`](../runbooks/claude-code-sagemaker.md) M4). The form is its prerequisite
for the Anthropic catalogue and nothing more. A reader who stops here has done a third of the work and
has no instrument that will tell them so.

- **2.1 — Where to submit it: `Sandbox` alone** (taken 2026-09-11 by the user). The two shapes are not
  equivalent:
  - **In `Sandbox` alone**, from the Bedrock console's Model catalog, as the infrastructure user. Access
    covers that account and no other.
  - **Once from `Management`**, through `PutUseCaseForModelAccess`, which the vendor documents as
    extending *"to child accounts automatically"*.

  The reason: principle 1 keeps the Management account bootstrap-only, and an org-wide grant would open
  Anthropic models in `Staging`, `Production`, `Data`, `Audit` and `Log Archive` — every account where
  D17 says no interactive compute runs and where nothing has asked for a model. The org-wide form is the
  right shape the day a second account needs one, and the cost of deferring it is one more form.

- **2.2 — [user] The answers.** The API reference gives the form's fields; the console renders the same
  six. The values, settled by the user 2026-09-11:

  | Field | Value |
  |---|---|
  | `companyName` | the institution's name |
  | `companyWebsite` | its site |
  | `industryOption` | **Banking / Financial Services** — pick the catalogue's nearest label, and use `otherIndustryOption` only if no banking label exists |
  | `intendedUsers` | the institution's data scientists — internal only, no external or public exposure |
  | `useCases` | data-science work: a coding assistant inside the institution's own development environment; code comprehension, refactoring, test writing and documentation over internal repositories; exploratory analysis support in notebooks. **No customer-facing application, no automated decisioning, no credit or risk scoring, no content generation for publication** |

  Write the exclusions as well as the inclusions. A use case stated only as what it is admits every
  reading of what it is not, and this form is the one place the institution's intent is on AWS's record.

- **2.3 — Read it back. Done 2026-09-11.** `get-use-case-for-model-access` stopped returning
  `ResourceNotFoundException` and returns a `formData` blob — the whole verification, with 0.3 as its
  negative control. **The blob is double base64 over a flat JSON object of the six fields**, so the
  record is readable after all; the submitted `useCases` reads narrower than 2.2's text and the user
  chose to keep it as submitted, reading the leading `". "` as an artefact of the console's own form.
  A re-submission is a `Put` and costs nothing if the wording is revisited.

- **2.4 — `InfrastructureAccess` can submit it, on or off the VPN. Read 2026-09-11.** In Sandbox the
  set carries `AdministratorAccess` and nothing else — no inline document, no permissions boundary —
  so `bedrock:PutUseCaseForModelAccess` is covered, and 0.6 holds against the ten policy documents.
  **It does not carry `DenyControlPlaneOffVpn`**: that fragment's `for_each` is the six persona sets,
  and this is the imported seventh. The console submission therefore works from any network.

- **2.5 — The form is a Terraform resource, and its one field is opaque.**
  `aws_bedrock_use_case_for_model_access` exists in `hashicorp/aws` 6.60.0 with a single required
  attribute, `form_data (string)`; the API takes `formData` as a **blob** on both `Put` and `Get`.
  So the six answers above would reach the code and every diff as base64, and the console keeps them
  legible. **Decision due 10:** submit by console and record the answers in the log (recommended), or
  adopt the resource and lose the reviewable form. The resource is worth knowing about either way —
  it means an org-wide form at the day 2.1 defers to has an authored shape.

### 3. Give the principal the reach, and find out whether it already has it

**Action:** establish that the caller of step 1's choice can invoke the three scoped models, and grant
what is missing. **Why:** the project role is authored by a blueprint (D26), not by this repository, so
*granting* is a different problem from *bounding* — INT-15 solved the second with
`environment_role_permission_boundary` and says nothing about the first. **Explanation:** reach is an
intersection (Lesson 28): the identity policy, the boundary, the SCPs and — here — the endpoint policy of
step 4 all have to agree.

**The scoped model set, settled 2026-09-11 by the user.** Three models, each with a job, all three
`ACTIVE` as `us.` profiles in `Sandbox` and all three **inference-profile only** — none is invocable by
its bare model id:

| Job | Model | `us.` profile |
|---|---|---|
| the primary model | Claude Opus 5 | `us.anthropic.claude-opus-5` |
| the cheaper alternative in the picker | Claude Sonnet 5 | `us.anthropic.claude-sonnet-5` |
| background tasks | Claude Haiku 4.5 | `us.anthropic.claude-haiku-4-5-20251001-v1:0` |

**The set is one list with four consumers** and they drift apart the moment one is edited alone
(Lesson 14): 3.3's resource scope, 4.4's endpoint policy, 5.2's pins and `availableModels`, and 7.5's
deny list, which must not catch any of the three.

- **3.1 — The role holds the foundation-model half and none of the profile half, so a grant is
  needed. Read 2026-09-11**, and it closes the first half of open question 8. The role carries three
  AWS-managed policies, no inline document, the D13 boundary, and the tag
  `EnableAmazonBedrockPermissions=true` — while **`EnableAmazonBedrockIDEPermissions` is absent**.
  Matching every `Allow` against the two ARNs a scoped invocation names:

  | Action | `inference-profile/us.anthropic.*` | `foundation-model/anthropic.*` |
  |---|---|---|
  | `InvokeModel`, `InvokeModelWithResponseStream` | **nothing matches** | `SageMakerStudioBedrockKnowledgeBaseServiceRolePolicy/BedrockModelInvocationPermission`, no principal-tag gate, conditioned only on a profile ARN being present |
  | `GetInferenceProfile` | **nothing matches** — every statement is scoped to `application-inference-profile/*` | — |
  | `ListInferenceProfiles` | **granted nowhere** | — |

  The two statements that look like they serve do not: `InvokeBRModel` requires the IDE tag the role
  does not carry, and `BedrockInvokeModelPermissions` requires the profile ARN to be `ArnLike` an
  **application** inference profile, a different resource type from the system-defined one. So the
  `Tooling` template's conditional Bedrock grants are real and land on the wrong resource for a model
  that is invocable only through a system profile (0.1, 0.2).

  **The boundary is not the constraint**: nine statements, ceiling `Allow * on *`, and no `bedrock:`
  action — 0.7 confirmed by reading rather than carried forward.

- **3.1a — `simulate-principal-policy` answers only with `aws:RequestedRegion` in its context, and
  `simulate-custom-policy` cannot answer.** Run from Sandbox without context, the first returned
  `explicitDeny` with `AllowedByOrganizations false` for `bedrock:InvokeModel*` and for the negative
  control `glue:GetDatabases`, which this role performs in the portal daily, while the global
  `sts:GetCallerIdentity` came back `allowed / true`. That shape is Control Tower's Region ceiling
  evaluated against a key the simulator does not invent, not a verdict a member account cannot read:
  with `--context-entries ContextKeyName=aws:RequestedRegion,ContextKeyValues=us-west-2,ContextKeyType=string`
  `glue:GetDatabases` reads `AllowedByOrganizations true` (Stage 11, 2026-10-18; reproduced on this
  role the same day). `simulate-custom-policy` caps each input policy at **2,000 characters**
  against SMUS documents of 4,720 and 54,912 bytes, so the identity layer cannot be isolated. And the role's trust
  policy admits only service principals and `awsds-sandbox-smus-provisioning`, so
  `InfrastructureAccess` cannot produce the principal: **3.1 is a reading, and 3.4's rule stands —
  the proof is step 6's call** (Lesson 22).
- **3.2 — [Claude] The minimum the client needs.** The vendor's policy is four actions plus a
  marketplace pair:

  ```
  bedrock:InvokeModel
  bedrock:InvokeModelWithResponseStream
  bedrock:ListInferenceProfiles
  bedrock:GetInferenceProfile
  ```

  **3.1 measured which of the four the role is missing: all but the `foundation-model` half of the
  two invoke actions.** `ListInferenceProfiles` is what lets the client resolve `opus` to a profile
  that exists in this account instead of guessing; without `GetInferenceProfile` the client recovers by retrying with the
  other request shape, so the cost of omitting it is a round-trip and not a failure. The vendor also
  asks for `aws-marketplace:ViewSubscriptions` and `aws-marketplace:Subscribe` under
  `aws:CalledViaLast = bedrock.amazonaws.com`. **Measure whether they are needed here** before adding
  them: the account reaches these models through the use-case form of step 2, and a `Subscribe` this
  estate never needs is a permission granted for a vendor sentence rather than for a call (Lesson 41).
- **3.3 — [Claude] Scope the resource, not just the action.** `Resource` is the profile ARNs of the three
  scoped models and the foundation-model ARNs they route to, never `*`:

  ```
  arn:aws:bedrock:us-west-2:<sandbox>:inference-profile/us.anthropic.claude-opus-5
  arn:aws:bedrock:us-west-2:<sandbox>:inference-profile/us.anthropic.claude-sonnet-5
  arn:aws:bedrock:us-west-2:<sandbox>:inference-profile/us.anthropic.claude-haiku-4-5-20251001-v1:0
  arn:aws:bedrock:*::foundation-model/anthropic.claude-opus-5
  arn:aws:bedrock:*::foundation-model/anthropic.claude-sonnet-5
  arn:aws:bedrock:*::foundation-model/anthropic.claude-haiku-4-5-20251001-v1:0
  ```

  An inference profile is an account resource and the foundation model is not, which is why the second
  group has no account field. Both are needed: authorization is evaluated against the profile *and*
  against each model it routes to. **The foundation-model ARN carries no region** on purpose — the
  profile routes to three of them (0.2), so a region-pinned ARN would authorize a third of the requests
  and refuse the rest, intermittently and by geography.

  **The document drafted from this shape validates clean**: `accessanalyzer validate-policy
  --policy-type IDENTITY_POLICY` returned zero findings over the six ARNs above for `InvokeModel*`,
  the three profile ARNs for `GetInferenceProfile`, and `ListInferenceProfiles` on `*`
  (2026-09-11). Validation is syntax and key names, not reach; the call is still step 6's.
  **Both ARN groups are now built from one map** in `sandbox/bedrock/`'s `models` variable, so the
  two lists cannot disagree about which models are scoped — which is the failure a hand-kept pair
  of lists has (Lesson 51).
- **3.4 — [Claude reads, user decides] Where the grant lives. 3.1 says one is needed.**

  **The blueprint gives a ceiling for every project role and a floor for none.** Measured 2026-09-11
  from the provider schema: `awscc_datazone_environment_blueprint_configuration` carries fourteen
  attributes and exactly one is policy-shaped — `environment_role_permission_boundary`, which is how
  INT-15 imposes D13 — and a boundary only subtracts. `provisioning_configurations` holds Lake
  Formation location registration and nothing else. **So there is no lever that grants to the project
  roles a blueprint creates**, and the shape that would have reached every project in the domain at
  once does not exist to be chosen or refused.

  What is left:

  | | Where the grant lives | Blast radius | What it costs |
  |---|---|---|---|
  | **(a)** | the blueprint's own template | every project | ruled out by 3.1: its grants land on `foundation-model/*` and none on the system profile |
  | **(b)** | a policy attached to the project role, named by Terraform | exactly the roles named | the role is the service's and is created *after* the slice; a new project needs a new attachment (Lesson 14), and the missing one is a refusal mid-session. A blueprint reconciliation may remove it — INT-15's open half |
  | **(c)** | a role **this repository authors**, reached by `awsCredentialExport` in the managed settings; its trust policy names the project roles allowed | exactly what the trust policy lists | an extra moving part in the image, and one thing to measure first: whether a same-account `sts:AssumeRole` needs an identity grant on the project role or the trust policy alone suffices |

  (c) is the only one where *which projects* is a value this repository writes rather than a
  consequence of where the attachment happened to land, and the only one whose grant sits on a
  principal no blueprint reconciles. It also gives cost attribution a dedicated principal, which 8.4
  says CloudTrail's `userIdentity` is otherwise the only instrument for.

  **Taken 2026-09-11 by the user: (b).** One line decided it against (c)'s advantages: in (c) the
  caller is a principal **outside `awsds-sandbox-project-boundary`**, and every other interactive
  call in this account is inside it. Buying "which projects is a list we write" with "the model is
  invoked from outside D13" is the wrong trade while there is one project. **(c) is recorded as the
  shape to adopt at a second business unit** (D35), when *which projects* stops being
  trivial — and it carries one thing to measure first, which (b) does not have to ask at all:
  whether a same-account `sts:AssumeRole` needs an identity grant on the calling role or the trust
  policy alone suffices.

  **The slice is [`terraform-live/sandbox/bedrock/`](../../../terraform-live/sandbox/bedrock)**,
  rank 52, `[P]`: one `awsds-<env>-bedrock-assistant` policy and one attachment per entry in
  `project_roles`. The role names are hand-written after a project exists, which is Lesson 14's
  cost accepted rather than avoided — and the attachment carries a **precondition that the role is
  under the D13 boundary**, because a hand-written name matching the pattern is the one way this
  could silently grant Bedrock to a principal outside the ceiling the decision was taken to keep.
  The procedure, in both the Terraform and the `aws` CLI form, is
  [`claude-code-sagemaker.md`](../runbooks/claude-code-sagemaker.md) **§P**.

  **Whatever is chosen, the step that proves it is a call, not a `get-role`.**

### 4. Put the call on the private path

**Action:** make `bedrock-runtime.us-west-2.amazonaws.com` resolve to an interface endpoint inside the
Sandbox VPC, and keep it out of the proxy. **Why:** step 0.8 measured that the call works today and
arrives *public*. **Explanation:** the perimeter conditions this estate writes — `aws:SourceVpc` and
`aws:SourceVpce` — are absent on a call that leaves through Squid, so a Bedrock invocation made now is
outside the data perimeter while looking exactly like one that is inside it.

- **4.1 — Done. The endpoints were always-on from `vpc-egress-v0.14.0` until decision 12's reversal of
  2026-10-09 made them the optional group `bedrock-base`: a session that runs the assistant raises
  `GROUPS=bedrock-base`.**
  `bedrock` and `bedrock-runtime` are in `sandbox/egress`'s `extra_services`, and the optional
  `bedrock` group is narrowed to what only the blueprints use, `bedrock-agent` and
  `bedrock-agent-runtime`.

  **The flag was the wrong shape for this consumer.** A group is per apply: `make up` without it
  destroys what it created. The assistant needs this path in every session a space runs, so it
  cannot live behind one. (This step first built a `bedrock-llm` group, and the user withdrew it
  2026-09-12 for that reason; the intermediate versions are in the log.)

  **One seam it introduces**, named in the module's map: a caller that does not carry the pair in
  `extra_services` now gets two agent endpoints with no control plane to talk to. `sandbox/egress`
  is the only caller naming any of them today.

  **The cost is permanent while the slice is up** rather than per apply: Sandbox 18 endpoints → 20,
  the estate's fixed rate 0.390 → 0.410 USD/h. It still leaves on `make down`.

  **Three tags, by the two-commit order in
  [`terraform-changes.md`](../runbooks/terraform-changes.md)**, because a tag is never moved:
  `v0.12.0` the group and the action-scope mechanism, `v0.13.0` a guard against naming two groups
  that shared a door, `v0.14.0` the restructure that dissolved both the group and the guard.

- **4.2 — Done 2026-09-12, by the user, on the second attempt.** `make up ENV=sandbox` — **no flag**,
  since 4.1 made the pair always-on. The first attempt produced no plan at all: `vpc-egress-v0.14.0`
  scoped an endpoint with a conditional whose branches disagree on the type of `Action`, `"*"` against a
  list. `terraform validate` answers `Success!` to it and a plan rejects it once per endpoint, so the
  defect reached origin across three tags with no gate that could have seen it (Lesson 54).
  `vpc-egress-v0.14.1` builds the scoped and the unscoped document separately and selects by `lookup`;
  the plan then read **`2 to add, 0 to change, 0 to destroy`**, which is also the proof the eighteen
  existing documents came out byte-identical. Two endpoints at ~USD 0.010/h each on top of the eighteen,
  `[E]`, and they leave on the next `make down` like everything else.
- **4.3 — Done 2026-09-12.** `NO_PROXY` is generated from each endpoint's own `dns_entry`
  (`vpc-egress-v0.14.1`), so the two names joined the list the moment the endpoints existed — in the
  **slice output**. The image carries a dated literal instead (6d decision 8), which is where the value
  actually reaches a process, and it was refreshed from the slice: **50 → 52 entries, nothing removed**,
  sha256 `fc11caaa3145fdef`, the two added being `bedrock.us-west-2.amazonaws.com` and
  `bedrock-runtime.us-west-2.amazonaws.com`. Two deliveries, and they are not the same act:
  - in the session at hand, `export NO_PROXY="$(terraform output -raw no_proxy)"` per
    [`sg-proxy.md`](../runbooks/sg-proxy.md);
  - durably, a rebuild with the new `--build-arg NO_PROXY_LIST`, which is step 5.4.

  **The endpoints and the bypass list are one change in two places** (Lesson 33): an endpoint without
  the bypass entry sends the call to the proxy and out to the internet, and the call still works, which
  is how this fails silently.
- **4.4 — Done, and this step's premise was wrong.** It said the endpoint's *default* policy allows
  every Bedrock action to every principal. **These endpoints have never carried the default**:
  `vpc-egress` has applied the trusted-networks document to every interface endpoint since Stage 3
  step 9 — organization principals and AWS service principals, nobody else. Read the module before
  writing what a control does (Lesson 30's neighbour).

  What `v0.12.0` adds is `endpoint_action_scopes`, a narrowing of that document **on the action
  axis** for a named endpoint. **4.1's restructure changed what it should be used on.** While the
  two endpoints belonged to an assistant-only group, scoping both was safe; as always-on
  infrastructure they are shared with the six SMUS `AmazonBedrock*` blueprints, and a list written
  for one consumer silently refuses the other with no denial naming the policy (Lesson 51).

  So `sandbox/egress/` scopes **`bedrock-runtime` only**, to the two invoke actions. That door
  carries invocation for every consumer, so the list is a statement about the service rather than
  about one caller, and a future runtime API does not silently acquire it. **`bedrock` keeps
  `Action = "*"`** under the organization condition, like the other nineteen. The list gained
  `bedrock:ApplyGuardrail` on 2026-12-04 with #476, its one entry for a single caller: `app-genai`'s
  `triage` calls that API itself from `v0.2.0` ([Stage 17](stage-17-sandbox-machine-learning.md) step 10.7).

  **What that gives up, stated rather than discovered later**: `PutAccountDataRetention` and
  `PutModelInvocationLoggingConfiguration` are control-plane calls and still traverse their
  endpoint. The first is covered org-wide by 7.5's SCP, which is the right layer for it; the second
  is [Stage 11](stage-11-dlp.md) step 5.6's question and has no control here yet.

  **The resource axis is deliberately not narrowed, reversing what this step used to ask for.**
  Scoping the endpoint to the six model ARNs would be a second copy of the grant's list, in another
  slice, with nothing comparing them — one intent in two places, which diverges (Lesson 33) — and
  the failure would be an invocation refused at the network layer for a model somebody had properly
  added to the grant. The action list has no such problem: it is a property of the service, and it
  changes when AWS adds an API rather than when a decision is taken here.

  An action absent from the list gets **no response and no denial naming this policy**, so an
  addition belongs with a measured refusal rather than with a guess.
- **4.5 — [Claude] Prove the door.** CloudTrail records `InvokeModelWithResponseStream` as a
  **management event**, so the organization trail already carries it with no data-event charge and no
  configuration. The reading is the `vpcEndpointId` field on the event, and the negative control is the
  proxy access log: `/awsds/prod/proxy` must contain **no** `bedrock-runtime` line for the same window.
  Two channels that do not share a failure mode, which is the test 6d used for `NO_PROXY` and the reason
  to use it again.
- **4.6 — [Claude] What the CloudTrail record does not contain.** `requestParameters` carries `modelId`
  and `responseElements` is `null`. So the estate gets **attribution without content**: who invoked,
  when, from which address and endpoint, against which model — and not one token of the prompt. That is
  the property step 7.4 is about to trade away if it turns invocation logging on.

### 5. Configure the extension, and put the configuration where it survives

**Action:** write the Bedrock settings into the image, not into a space. **Why:** `/home/sagemaker-user`
survives an app restart and dies with the space; a new space starts with nothing.
**Explanation:** this is 6d decision 8's shape again — a value that must be present before anything runs
belongs in the image — and Claude Code has a file made for it.

- **5.1 — [Claude] The credential, decided by principle 2.** The vendor offers five ways to authenticate:
  `aws configure`, static access keys, an SSO profile, `aws login`, and an **Amazon Bedrock API key**
  (`AWS_BEARER_TOKEN_BEDROCK`). The API key is a long-lived credential, and principle 2 admits none
  anywhere in this estate — **it is refused here, not weighed**. In a space, none of the five is needed:
  the container already carries the project role's credentials and the SDK's default chain finds them.
- **5.2 — [Claude] The institution's file, `/etc/claude-code/managed-settings.json`.** Managed settings
  sit above every other level and nothing a user writes overrides them. The image writes it:

  ```json
  {
    "env": {
      "CLAUDE_CODE_USE_BEDROCK": "1",
      "AWS_REGION": "us-west-2",
      "ANTHROPIC_MODEL": "us.anthropic.claude-opus-5",
      "ANTHROPIC_DEFAULT_OPUS_MODEL": "us.anthropic.claude-opus-5",
      "ANTHROPIC_DEFAULT_SONNET_MODEL": "us.anthropic.claude-sonnet-5",
      "ANTHROPIC_DEFAULT_HAIKU_MODEL": "us.anthropic.claude-haiku-4-5-20251001-v1:0",
      "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"
    },
    "availableModels": ["opus", "sonnet"],
    "skipWebFetchPreflight": true
  }
  ```

  `ANTHROPIC_MODEL` pins the session's model; the three `ANTHROPIC_DEFAULT_*_MODEL` keys pin what each
  alias resolves to, so a later default change in the client does not silently move this estate onto
  another model. **Pinning is not cosmetic**: without it an alias resolves to the client's built-in
  default, which changes with the client version. `availableModels` is the lock, set 2026-09-11 by the
  user: it constrains `/model`, `--model` and the `model` key in a user's own file, so nothing outside
  step 2's declared use case and step 3's resource scope is reachable from the picker. **Verify the
  entries rather than trusting this block** — the list is matched against what the picker offers, and
  `/model` at the first session is the instrument.
- **5.3 — The background model is a pin, and leaving it out was a defect in this plan.** Background work
  — session titles and the like — runs on the small/fast model, and on Bedrock that is **the default
  Sonnet** rather than a Haiku, because Haiku may not be enabled in every account. **But a selected
  primary model overrides that**: the vendor states that when a session sets `ANTHROPIC_MODEL`,
  background tasks use *that* model. So 5.2's block **without** `ANTHROPIC_DEFAULT_HAIKU_MODEL` would
  have run session titles on **Opus 5**, at 27.50 per 1M output tokens, for work a Haiku does.

  **Taken 2026-09-11 by the user: Haiku 4.5.** `ANTHROPIC_DEFAULT_HAIKU_MODEL` is the only key that
  moves background work to a Haiku-class model, and the rates make the size of the mistake it repairs
  visible — Haiku 4.5 is **1.10 / 5.50** against Opus 5's **5.50 / 27.50** and against the Sonnet 4.5
  default's **3.30 / 16.50** (step 8's table). The model is `ACTIVE` as a `us.` profile in `Sandbox` and
  is in step 3.3's scope, **which is the half that fails loudly if it is forgotten**: an unscoped
  background model is a refusal in the middle of a working session rather than a wrong bill.
- **5.4 — Done 2026-09-12, by the user.** `default-v0.3.0` built on the buildbox and pushed to both
  repositories — `base` `sha256:97cf219d80fc5539…`, `dev-env` `sha256:bd78c976195fe20c…` — then
  registered as **image version 3** against that digest and attached to the domain on both app types.
  The plan was §B's prediction exactly, `1 to add, 0 to change, 1 to destroy`, and the slice re-plans
  `No changes`. In ECR the image is 74.7 MB smaller than `default-v0.2.0` (7,256,923,087 →
  7,182,175,890 bytes), the Julia cache removed net of `rust-src` added. It carries four changes
  against `default-v0.2.0`, all of them in the repository — the fourth, no Julia precompilation cache,
  is not this stage's:
  - **the managed settings file** (5.2), as `gitlab/awsds/dev-env/dev-env/claude-code/managed-settings.json`
    `COPY`d to `/etc/claude-code/`. A side file rather than a heredoc: this Dockerfile carries no
    `# syntax=` directive, so a shell heredoc inside a line-continued `RUN` does not work, and a
    side file is reviewable as JSON. **An unparseable managed-settings.json is ignored silently** —
    every key stops applying and the session runs on the client's own defaults against
    `api.anthropic.com` — so `pre-commit`'s `check-json` now covers `gitlab/**.json` and the image
    re-parses it at build time;
  - **`rust-src`**, already in the rustup profile since 2026-09-11;
  - **the `NO_PROXY_LIST`**, which is what blocked the build until 4.3. Step 4 made the two Bedrock
    endpoints always-on, so the slice's generated list grew to 52 entries against the image's 50. It
    cannot be written by hand — eight names in it are not derivable from a service token, which is why
    it is read from the slice — so the refresh needed `sandbox/egress` **up**. Refreshed 2026-09-12,
    sha256 `fc11caaa3145fdef` on both sides (`./aws/devenv.py` DE-3). The bump's order is [`dev-env.md`](../runbooks/dev-env.md) §B — apps gone first, a
  detach is `[]` — and the registered version freezes to a digest, not a tag.
- **5.5 — [user] The one setting the image cannot carry.** *Disable Login Prompt*
  (`claudeCode.disableLoginPrompt`) is a **VS Code** setting, not a Claude Code one, and
  `remote-ide.md` §E says the two IDE servers in a space keep **separate settings files**. So it is set
  once per surface: `~/.vscode-server/data/User/settings.json` for the remote session and
  `~/sagemaker-code-editor-server-data/data/User/settings.json` for the portal's Code Editor. A
  configuration that works in one surface and not the other is this file's most common failure, and it
  has bitten the estate once already (6d 8.4).

### 6. The first session, and what it is allowed to touch

**Action:** open the extension in a remote session and ask it one question about real code.
**Why:** every step above is a claim until a token is spent. **Explanation:** this is the step that
produces the readings steps 7 and 8 need, so it is run deliberately and read afterwards, not repeated
until it works.

**Ran 2026-09-12, and it answered — after four refusals, each naming a different missing act.** The
order the refusals arrived in is the order the runbook's §M now carries: the Region ceiling (M5), the
model agreement (M4), the generation gate (M4), and the identity grant (§P) for a model outside the
`models` map. The session that finally replied ran on **Haiku 4.5**, the only one of the three scoped
models AWS will invoke for this account, on a `managed-settings.json` **edited by hand inside the
container** — a measurement, not a configuration, and it dies with the app.

- **6.1 — [user] Ask one question**, in a repository that holds no governed data, on a space started
  from `default-v0.3.0`. **Done.** The extension opened a session with no login screen, the picker
  offered `Default / Sonnet / Opus`, and the first prompt hung and then dropped back to the login
  screen — which is what the client does when a call fails in a way it reads as authentication. **The
  client's own error is not readable from the extension**; the refusal text lives in CloudTrail and in
  the CLI. A session opened from the space's terminal, or a direct `bedrock-runtime invoke-model`, is
  the instrument (§M's M6).
- **6.2 — [Claude] Read the egress by host. Done, and it passes.** `/awsds/prod/proxy` over the
  session's hour carries **no `bedrock` and no Anthropic name**, under a negative control that matters
  more than the absence: the space's own address `10.20.60.99` is in that same window, tunnelling to
  `idetoolkits-hostedfiles.amazonaws.com` and being refused `default.exp-tas.com` with `403
  TCP_DENIED`. The instrument was watching (Lesson 62). *The original pass condition follows.*
  `/awsds/prod/proxy` for the session's window. **The pass
  condition is that no Anthropic name appears at all** — not `api.anthropic.com`, not
  `downloads.claude.ai`, not `statsig` or either Datadog intake. On Bedrock the vendor documents metrics,
  error reports and `/feedback` as **off by default**, and step 5.2's
  `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` closes the session-quality survey, which is on by default
  even there. A line on any of those names is a finding about the configuration, not about the network.
  **WebSearch is not available at all on Bedrock**, so no search host can appear either; `/logout` is
  likewise unavailable, authentication being the container's AWS credentials.
- **6.3 — [Claude] Read the invocation. Done, and it passes.** Fifteen
  `InvokeModelWithResponseStream` events with **no `errorCode`**, each carrying
  `vpcEndpointId: vpce-0171b785473053321`, `sourceIPAddress: 10.20.60.99`, the project role as
  `userIdentity`, `requestParameters.modelId` naming
  `us.anthropic.claude-haiku-4-5-20251001-v1:0`, and `responseElements: null` — attribution without
  content, which is 4.6's property measured rather than asserted. **One streaming invocation writes two events** (a non-streaming `InvokeModel` writes one, measured the same day):
  one with `requestParameters.modelId` and a sibling with `requestParameters: {}`, so a count doubles
  and a `modelId` filter halves. Event History lags several minutes; the earlier denied attempts
  appeared promptly and the successful ones did not, so an absent event is not yet a missing call.
- **6.4 — [Claude] Read the token volume. Not taken.** The session that answered ran with all three
  aliases pinned to Haiku, so its accounting describes neither the scoped set nor the primary/background
  split. Decision 14 settled the models and `default-v0.4.0` carries them, so it is **ready to take**,
  and `./aws/bedrock-usage.py` is the instrument. **The window has to hold one session and nothing
  else**: every space invokes as the project role and neither channel names the space. The session
  runs on the default model (Opus 4.5) with a task of real length and several turns, since it is the
  accumulated context that costs; the start and end are marked by Claude in UTC as the user reports
  them, and the window is read after the channels' publication lag. **Not run on 2026-11-22**: the
  user took the window out of §N.9's day 3 and left it to a later sitting, `promotion.md` §N.6 item 7's,
  SB1 in §N.12.1 ([the log](../../log/log-stage-06e-claude-code-bedrock.md)). The instrument's baseline
  is read again just before the window: the account called models on §N.9's days 2 and 3, after the
  baseline of 2026-11-20.

### 7. Does this meet the data-protection requirement

**Action:** answer the question the stage was asked, in writing, with each clause attached to its
evidence; then turn the two clauses that are defaults into controls.
**Why:** *"nothing that transits the model may be persisted outside the private cloud, nor be readable by
anyone outside the institution"* is a requirement, and a requirement satisfied by a vendor default is
satisfied by something nobody in this estate controls (Lesson 5). **Explanation:** the answer is
**yes, with three qualifications and two controls owed**, and the qualifications are the useful part.

- **7.1 — What the vendor states, and where.** The statements that carry the answer are not
  interchangeable:
  - **Bedrock's default is zero data retention and zero operator access.** *"Amazon Bedrock uses a zero
    operator access (ZOA) data security model. This means no operators of the service can access model
    input or output. Also, Amazon Bedrock uses a zero data retention (ZDR) data security model. This
    means that by default, Amazon Bedrock does not store model inputs or outputs."*
  - **The model provider receives nothing.** Each provider's models run in a Bedrock-owned deployment
    account: *"Because the model providers don't have access to those accounts, they don't have access
    to Amazon Bedrock logs or to customer prompts and completions."* The retention page adds that content
    sharing with model providers *"is not supported today"*, and that the legacy `provider_data_share`
    mode grants a permission that is not exercised.
  - **The default has named exceptions, and they are per model.** For **Claude Fable 5 and Fable 5.1**,
    *"all traffic will be retained for up to 30 days for automated offline abuse detection"*, with
    classifier-flagged traffic subject to human review by AWS. Several OpenAI models retain
    classifier-flagged traffic. **Opus 5 is on neither list**, and the retention page's own example names
    Claude Opus 4.8 as a model whose `allowed_modes` includes `none`, so *"data is not retained whatever
    mode you set"*.

  **The third statement is the one that decays.** It is a list on a vendor page, it grew when Fable 5
  shipped, and a model added to it tomorrow would change this estate's answer without changing anything
  in this repository. 7.2 is the instrument that reads it rather than trusting it.

- **7.2 — The account has declared nothing, and the per-model reading has no API. Read 2026-09-11.**
  `get-account-data-retention` returns `{"mode": "inherit"}` with no `updatedAt`: it has never been
  set. The enum, from the service model the CLI ships:

  | mode | what the API documents |
  |---|---|
  | `default` | the standard data handling **for the model** applies |
  | `none` | zero data retention |
  | `aws_review` | AWS may review the request data, which is not shared with the model provider; a model must support the mode to be invoked under it (in the model of `aws-cli/2.37.12`, read 2026-10-18; 7.5's `StringNotEquals` on `none` denies it like the others) |
  | `provider_data_share` | data may be shared with the model provider |
  | `inherit` | **no data retention mode is set at this scope** |

  So the requirement rests today on the per-model default and on nothing this estate has stated —
  Lesson 5's shape exactly, and the reason 7.5 gains a step it did not have.

  **`allowed_modes` is not in the Bedrock API, and neither is the effect of setting the mode.** The
  field is absent from `get-foundation-model`, `list-foundation-models`,
  `get-foundation-model-availability` and `list-foundation-model-agreement-offers` — whose
  `termDetails` carries pricing, legal and support terms and nothing about retention — and no shape
  matching `allowed` exists in any of the eight `bedrock*` service models the CLI ships
  (`aws-cli/2.36.18`). **Measured 2026-09-11 with the account already at `none`: all thirteen Anthropic
  models in `us-west-2` read `AUTHORIZED / AVAILABLE / AVAILABLE`, `claude-fable-5` and
  `claude-fable-5-1` among them** — the two the vendor names as retaining every prompt for 30 days with
  human review. So this step's claim that such a model becomes *unavailable* rather than quietly
  retaining is **unverified, by an instrument that would not have shown it either way** (Lesson 62).
  Where `none` bites is presumed to be the invocation, and nobody here has seen it. **7.2a is the step
  that would.** The
  load-bearing half of this step is a vendor-page or console reading, dated when it is taken — which
  makes 7.1's third statement decay with nothing watching it, and makes the **mode deny of 7.5 the
  only mechanical guard**. A model whose minimum is `aws_review` is then **unavailable** rather than
  quietly retaining, which is the failure mode to want.

- **7.2a — [Claude reads, user decides] A negative control for `mode: none`, which nothing else
  provides.** Invoke a model the vendor names as retaining — `us.anthropic.claude-fable-5` — and read
  the refusal. A refused call costs no tokens, and the two outcomes are both worth having: a refusal
  naming the retention mode proves the account setting is enforced where it matters, and a **success**
  is a finding of the first order, because it would mean `none` is a label on an API and not a control.
  It runs as the infrastructure user, not as the project role: the scoped grant of step 3 names three
  profiles and Fable is not among them, so the probe must not be widened into the grant. **Decision due
  11:** run it, or accept the vendor's sentence and record the acceptance with its date.
  **Overtaken by 7.5 on 2026-09-12, as written.** `DenyInvokingModelsThatRetain` now refuses this exact call
  before the retention mode is consulted — measured in `Policy Canary`, refused naming `p-1fp032g8` — so
  the probe would read the SCP, which is already proven, and never reach the mode. The one principal no
  SCP restricts is in `Management`, which holds no model access by decision 2. **The probe needs a
  carve-out to mean anything**: a condition on `DenyInvokingModelsThatRetain` exempting one named probe
  principal, applied for the sitting and removed after, so that the refusal — or the success — belongs to
  the mode alone.

- **7.3 — The residency qualification, which no setting removes.** `us.anthropic.claude-opus-5` routes to
  **us-east-1, us-east-2 and us-west-2** (0.2). A prompt is therefore *processed* outside `us-west-2`
  some of the time, inside AWS, over AWS's network. **D1 says the region is a variable, and this is the
  estate's first resource that cannot honour it.** There is no narrower option — 0.1 makes the bare
  model id uninvocable and `global.` routes wider — so the choice is `us.`, at a 10% premium (0.4),
  recorded as a named exception in `docs/AWS_STATE.md` rather than left for a later reader to discover.

  **"Under ZDR nothing is stored there" was written from an unmeasured premise, and the premise is
  false** (corrected 2026-09-12). The retention mode is a property of the account **and the Region**:
  `get-account-data-retention` answers independently per Region, and this account reads `none` in
  `us-west-2` and **`inherit` in `us-east-1` and `us-east-2`** — `inherit` being the same reading 7.2
  found here before M1 and called *declaring nothing*. So on 2026-09-12 zero retention was declared in
  one of the three Regions a prompt is processed in. What is **not** measurable from here is whether
  cross-Region inference obeys the source Region's setting or the destination's; no instrument answers
  it and the vendor pages do not say. The repair does not wait on that answer — declare `none` in all
  three — and it needs `bedrock:PutAccountDataRetention` added to the Region-ceiling exemption first,
  because the write is refused in the other two Regions and so is the read that would show it. **Owed.**
  This is Lesson 37's shape: a conclusion in the perfect tense, carrying no measurement, standing
  beside neighbours that carried three.

- **7.4 — Model invocation logging stays off here, and the question moves to Stage 11** (taken
  2026-09-11 by the user). It is off (0.5). Turning it on writes **the full prompt and the full
  completion** to an S3 bucket or a CloudWatch log group **in this account** — inside the private cloud,
  which is what the requirement permits, and durable, which is what the requirement was written against.
  The trade is exact:
  - **on** buys `objectives.md`'s fourth DLP problem, exfiltration detection, on the one channel where a
    model sees governed data. It costs a durable copy of every prompt, which becomes a Macie subject at
    Stage 11 and a retention obligation at Stage 12.
  - **off** keeps 4.6's property — attribution without content — and leaves the assistant channel
    invisible to content inspection.

  The reason is not cost: turning it on creates the exact artefact the requirement is about, and doing
  that before the threat model exists decides the question in the wrong order. **The obligation is
  written into [Stage 11](stage-11-dlp.md) step 5.6 and its decision list, not only here** — a deferral
  recorded at the deferring end is a promise the receiving stage never gets (Lesson 34). That step
  carries what this one would have had to invent: the CMK, the lifecycle, the Macie scope and the
  trail's own retention are already decided there for the buckets beside it.

- **7.5 — [Claude] Turn the default into a control.** 7.2 measured that the account reads `inherit`,
  so this step gained a prerequisite it did not have: **the mode has to be set before it is frozen**,
  and the deny alone leaves the account declaring nothing.

  **Since 2026-09-12 this is the step holding the requirement on its own.** Decision 16's exemption
  put `bedrock:PutAccountDataRetention` outside the Control Tower Region ceiling, which until then
  confined the write to `us-west-2` as a side effect nobody designed. Every principal in the
  `Interactive` OU can now set the mode in every Region, `inherit` included. The mode is correct in
  all 17 and nothing keeps it there.

  **The premise is measured, 2026-09-12, and it was the last thing blocking this step.** The condition
  below is `StringNotEquals` on `bedrock:DataRetentionMode`, and such a condition evaluates TRUE when
  the key is absent from the request — so if `PutAccountDataRetention` did not publish it, this
  statement would be a blanket deny on the action, `--mode none` included. **It publishes it.** The
  statement was parked on the `Policy Test` OU as a throwaway document rather than tested by amending
  the root document, because the root document already reaches `Policy Canary` and a blanket deny
  landing there would have stranded every retention write in the organization at once. Three calls as
  `awsds-policy-canary` in `us-west-2`: `--mode none` with nothing attached **succeeded** (15:56:38Z),
  the same call with the document attached **succeeded** with a fresh `updatedAt` (16:05:22Z, so a
  write and not a no-op), and `--mode inherit` was **refused naming `p-ojm4ldiw`** — the throwaway's
  own id. The first call is what makes the third attributable. Detached and deleted in the same
  sitting; the document is kept as
  [`canary/awsds-canary-scp-bedrock-retention-mode.json`](../../../terraform-live/identity/org-policies/canary/awsds-canary-scp-bedrock-retention-mode.json).

  **The mode enum has four values, not the two this file discussed** (measured the same day):
  `default`, `none`, `provider_data_share`, `inherit`. The condition catches the other three, so the
  statement is unchanged — but **`provider_data_share` is the value the requirement is about**, and it
  was written here without anyone having read the enum.
  - **7.5a — [Claude⚡] Set the account's mode to `none`. Done.** `us-west-2` 2026-09-11, the other
    sixteen 2026-09-12 (decision 16). It is a write, and it is what turns the vendor's default into
    this account's own statement. **It has no Terraform resource and no CloudFormation type** — nine
    `aws_bedrock_*` resources in `hashicorp/aws` 6.60.0 and 29 `AWS::Bedrock::*` registry types,
    none an account setting, so `awscc` offers nothing either (Lesson 8 checked, 2026-09-11). It
    joins account-level BPA on the standing list of settings this estate manages by hand, with the
    SCP below as the thing that keeps it there.
  - **The condition key exists, measured.** `accessanalyzer validate-policy` accepted a statement
    conditioned on `bedrock:DataRetentionMode` and rejected the one beside it conditioned on
    `bedrock:NoSuchConditionKeyAtAll` (`INVALID_SERVICE_CONDITION_KEY`), so the silence on the real
    key is a reading rather than an absence (2026-09-11). It establishes the key is in the service's
    catalogue, not that `PutAccountDataRetention` publishes it at request time — **that is the
    canary's, and it answered on 2026-09-12: the key is published.** See the block above.
  - **Deny any retention mode but `none`.** The write actions publish a `bedrock:DataRetentionMode`
    condition key, so a deny on `bedrock:PutAccountDataRetention` where the mode is not `none` makes it
    impossible for anyone in the organization to opt this estate into retention — including by accident,
    including in an account nobody is watching. A model that then requires `aws_review` becomes
    **unavailable** rather than quietly retaining, which is the failure mode to want.
  - **Deny the models that require retention**, by name, on `bedrock:InvokeModel*`. **Measured
    2026-09-11: the two are `anthropic.claude-fable-5` and `anthropic.claude-fable-5-1`, both present
    in `us-west-2` and both reading available** — so this is written against model ids rather than
    against a vendor page. **Read again 2026-11-22: the page names Fable 5.2 too**, and the deny is
    written for its model and its two profiles, applied with decision 17's `identity/org-policies` change. It stopped being belt to 7.5's braces the moment 7.2 found that nothing
    reads the mode's effect: **a deny is the only half of this pair the battery can prove**. It goes
    stale in the safe direction: a new retaining model is not on the
    list and is caught by the mode deny instead. **It must not catch step 3's three models** — write it
    as a deny on the named retaining models, never as an allow-list of the scoped ones, or the next
    model this estate adopts is refused by a document nobody thought to open.

  **`awsds-org-scp-baseline.json` carries them** (taken 2026-09-11 by the user). **Applied
  2026-09-12**: `0 to add, 2 to change, 0 to destroy` — the document updated in place, id unchanged,
  so the root attachment never moved and there was no instant without a baseline; the second change
  is the `Interactive` document's description, which still named `Development` in an OU it left at 6b
  and named neither statement decision 15 added. Re-plan `No changes`. The document goes 1,651 → 2,395
  minified bytes, against the 5,120 ceiling. **Re-probed where it lives** rather than read back:
  `--mode none` succeeded (16:18:02Z), `--mode inherit` was refused naming **`p-1fp032g8`** — the
  baseline, not the deleted throwaway — `invoke-model` on `us.anthropic.claude-fable-5` was refused by
  the same id **on the inference-profile ARN**, the *must still succeed* trio passed, and
  **`us.anthropic.claude-haiku-4-5-20251001-v1:0` still answered from `Sandbox`**. That last control is
  the one worth keeping: the failure these statements could cause is not a retaining model answering,
  it is the **scoped set going dark** from a resource list written one character wrong.

  **Six resource ARNs, not two.** The two foundation-model ids plus a `us.` **and** a `global.`
  inference profile for each — all four measured `ACTIVE` 2026-09-12. The refusal named the
  *inference-profile* ARN, so a statement listing only the model ids would have left the route an
  invocation actually takes wide open.

  It is attached at the **root**, so it reaches every account in the organization — **with the exception every SCP has: it does
  not restrict the Management account**, even attached at the root. That is acceptable here and it is not
  nothing: it means the control rests on principle 1 for Management, and the only thing that keeps
  Management out of scope is that nobody invokes a model there. Decision 2 keeps the model-access form
  out of Management for the same reason, and the two reinforce each other.

  Per the standing rule, the battery is re-run and `POLICIES.md` gains its rows in the same sitting
  ([`scp-battery.md`](../runbooks/scp-battery.md)). The battery is also the instrument that answers
  whether the deny bites: an amended ceiling means editing `probes.py`, never reading the document back.
  **The rows ran on 2026-10-17**, in the `root` phase on `Policy Canary`: the mode pair and one invocation
  per retaining profile, every one as expected and each refusal naming the baseline.

- **7.6 — The residuals, stated rather than closed.** None of these is a defect in the design; each
  is a place where the requirement's boundary is the operator rather than the perimeter.
  - **The transcript is a local plaintext copy.** Claude Code writes session transcripts to
    `~/.claude/projects/` on the machine it runs on, for 30 days by default (`cleanupPeriodDays`). In a
    space that is the EBS volume — inside the estate, encrypted — and it is still a copy of whatever the
    model was shown, in a place no Lake Formation grant governs (Lesson 1).
  - **The remote session is a file channel the plane cannot see.** `remote-ide.md` §N already records it:
    a file crosses in either direction inside the data channel, no name reaches Squid, no query reaches
    the DNS Firewall. A transcript is a file. This stage adds a reason to care about a channel Stage 11
    already owns.
  - **ZDR is about persistence, not about reading.** The model is handed whatever the operator and the
    project role can reach, and in a Sandbox space that includes the governed lake. Bedrock guarantees
    the content is not stored outside and not readable by anyone outside; it guarantees nothing about
    what the operator chose to put in the prompt. **That is the control the institution exercises through
    people and policy**, and it belongs in Stage 11's threat model with its own accepted-risk row.

### 8. Cost, and the ceiling this estate actually has

**Action:** measure a session, then decide whether the assistant fits.
**Why:** the rates are measured (0.4) and the volume is not, and the volume is the number that decides.
**Explanation:** this is the first thing in the estate that bills **per use with no ceiling** — an idle
space costs its instance, an idle endpoint costs 0.010/h, and an idle assistant costs nothing while a
busy one has no upper bound at all. `make down` does not reach it.

- **8.1 — [Claude] The rates of the scoped set, and the arithmetic that matters.** Per 1M tokens,
  `us-west-2`, the `us.` profiles, from `AmazonBedrockFoundationModels`. The set is decision 14's; the
  rows for the refused `claude-opus-5` and `claude-sonnet-5`, and the one-model delta the switch cost,
  are [`docs/PRICING.md`](../../PRICING.md)'s:

  | Model | Input | Output | Cache read | Cache write, 5 min |
  |---|---|---|---|---|
  | Opus 4.5 — primary | 5.50 | 27.50 | 0.55 | 6.875 |
  | Sonnet 4.5 — the picker's alternative | 3.30 | 16.50 | 0.33 | 4.125 |
  | Haiku 4.5 — background | 1.10 | 5.50 | 0.11 | 1.375 |

  **What a session spends on is cache, not output** — the opposite of what this step first said,
  measured 2026-09-12 over the day's testing (three spaces, several short sessions, **not** 6.4's
  single session). Priced at the rates above, USD **1.30** for the UTC day, of which **cache writes
  52%**, cache reads 32%, output 15% and uncached input 1%. The client re-sends and caches its whole
  context every turn, so the output rate — five times input — is not where the money goes. That
  reading also bounds the figure from below: CloudWatch does not separate a 5-minute cache write from a
  1-hour one, the 1-hour rate is higher (Opus 4.5: 11.00), and Cost Explorer's usage types are what
  settle it. **Do not project a month from it** (Lesson 6, and Lesson 7 — a rejected-on-cost option
  goes stale in the direction that flatters the rejection): 6.4 is the reading to decide against.

  **The instrument is `./aws/bedrock-usage.py`**: with no argument this month to now, or one window
  with an explicit offset. It reconciles CloudWatch with itself and with CloudTrail before it prices
  anything, and it reports an empty window as unverified rather than as agreement.

  Two spellings of the usage type coexist in that offer file and a parser over it must handle both:
  the newer models publish `USW2_input_tokens_standard-Units`, the older ones
  `USW2_InputTokenCount-Units`.
- **8.2 — The endpoint cost is separate, known, and optional again.** Two interface endpoints at
  ~USD 0.010/h each add **~0.020/h** to a Sandbox session raised with `GROUPS=bedrock-base`, the
  optional group decision 12's reversal made of them on 2026-10-09; a session without the flag pays
  the default set alone (`docs/plan/cost-model.md`, "Per session"). They go away with `make down`.
- **8.3 — [Claude reads, user decides] The alarm, and the deferral it collides with.** D12 left the
  USD 50 budget notifying **nobody**, and that deferral was taken when nothing in the estate could spend
  quickly. This can. **Decision due 6:** either close D12's deferral here — a budget notification with a
  real subscriber — or accept a manual daily read for the first week and name the date it is revisited.
  Recommended: close it. A per-use service with no ceiling and no notification is the shape of the
  invoice nobody sees coming. A budget can be filtered to one Bedrock model since 2026-10-08 (read
  2026-10-18, PR #189).
  **Taken 2026-11-17 by the user** (a card at 23:45 UTC, *"Ligar aviso e detecção de anomalia"*): the
  deferral closes here. The D12 budget notifies an e-mail subscriber at 50, 80 and 100% of its ceiling,
  and Cost Anomaly Detection runs beside it, both the user's acts in Management's console and both free.
  The thresholds follow the ceiling, whose number is [Stage 12](stage-12-observability-finops.md)
  decision due 2's.
- **8.4 — [Claude] Attribute the spend.** Invocation logging is off, so `identity.arn` grouping is not
  available; the attribution instruments that remain are CloudTrail's `userIdentity` per event and
  Cost Explorer by usage type. Per-request metadata tagging exists and needs a caller that sets it,
  which this client does not. **Read 2026-09-12**: the evening's 45 invocations were **all the one
  project role**, all through the runtime endpoint, from three space addresses (`10.20.43.114` 20,
  `10.20.61.134` 14, `10.20.64.199` 11). **The source address is the only field that separates one
  space from another**, and it changes at every app restart, so a window attributes spend to a space
  only while its app runs; nothing attributes it to a user.

### 9. Close

- **9.1 — Done at planning time.** `docs/PRICING.md` §5 carries the `AmazonBedrockFoundationModels`
  correction and both tables, dated 2026-09-11. What execution added: the rates hold against a
  **second, independent source**, `list-foundation-model-agreement-offers`' rate card, and a batch
  tier exists on the `us.` profile as well as on `global.` (0.4).
- **9.2 — [Claude] `docs/NETWORK.md`.** Two endpoints, the new `bedrock-llm` group, the `NO_PROXY` count,
  and the fact that the Bedrock name is on the compute plane's allow-list *and* on the bypass list —
  which is not a contradiction but is the kind of sentence a later reader has to be told once.
  `./scripts/check-network-doc.py` is the mechanical half.
- **9.3 — [Claude] `POLICIES.md`**, one row per new `Sid`, in the sitting that attaches them (7.5).
- **9.4 — Done 2026-09-12.** `docs/AWS_STATE.md` gains **`EXC-07`**, 7.3's residency exception — the
  estate's first resource that cannot honour D1, with the reading that a *one*-Region profile would
  be the finding — and **`INV-18`**, the account's Bedrock posture: `mode: none` with its timestamp,
  the form present, invocation logging off, the three models `ACTIVE` and inference-profile only,
  and every other account at `inherit`. `INV-18` names its instrument (`bedrock.txt`, `BR-1`..`BR-4`)
  and says what is **not** readable: whether `none` is enforced.
- **9.5 — [Claude] `docs/REFERENCES.md`**, the vendor pages this stage was written from.
- **9.6 — The runbook exists**, [`claude-code-sagemaker.md`](../runbooks/claude-code-sagemaker.md),
  written 2026-09-11 at the user's request with **§M complete** — the retention mode and the form, the
  two acts that enable the model — and §I, §U and §V carrying what is settled, each marked where it
  describes something unbuilt. `CLAUDE.md`'s routing row was added in the same sitting, after the
  re-trim it needed. It still owes whatever step 6 finds. **It is written for two audiences that do not overlap**, and
  that is its whole shape: the infrastructure engineer configures this once for everyone and never opens
  the IDE; the data scientist opens the IDE and never touches an account. A runbook that mixes them makes
  each read past the other's half.

  | Section | Audience | What it holds |
  |---|---|---|
  | **§M — Enabling the model** | infrastructure | the use-case form and its answers (step 2), which account submits it and why not Management, `get-use-case-for-model-access` as the before-and-after reading, the scoped model set with its `us.` profile ids, and the fact that access is granted on submission rather than approved |
  | **§I — What the infrastructure configures** | infrastructure | the `bedrock-llm` endpoint group and the `NO_PROXY` that must move with it (step 4), the IAM grant and its resource scope (step 3), the endpoint policy, the managed settings file the image writes (5.2), the image bump that delivers it (5.4), the retention SCP (7.5), and the budget notification (8.3) |
  | **§U — What the user configures** | the data scientist | installing the extension **into the remote session** rather than the portal's Code Editor, *Disable Login Prompt* per surface (5.5), what `/model` should offer and what it means if it offers more, how to confirm the session is on Bedrock (`/status` naming the provider and the resolved region), and the failures with their causes |
  | **§V — Reading it back** | both | one instrument per question, read-only: the CloudTrail event with its `vpcEndpointId`, the proxy log's silence on `bedrock-runtime`, the retention mode, and the token counters |

  **§U says what a user cannot change**, since managed settings sit above every other level: the
  provider, the region, the model pins and the picker's contents are the institution's, and an attempt
  to override one in `~/.claude/settings.json` is ignored rather than refused — which reads like the
  setting not working.

  Its row in `CLAUDE.md`'s routing table was added the day the file was created, after the re-trim it
  needed: the file stood at 39,856 bytes against a 40,000-byte gate and now stands at 39,900, so the
  next sitting that adds to it re-trims again.

---

## Verifications

| | Question | Answered by |
|---|---|---|
| (i) | Does the form exist, and did it change anything? | **Answered 2026-09-11**: it exists (2.3, against 0.3), and it changed nothing any control-plane reading here can see (0.9) |
| (ii) | Can the principal of step 1 invoke **each of the three scoped models**, measured by a call rather than by a policy read? | **Answered 2026-09-12, in two channels.** Haiku 4.5 in step 6; Sonnet 4.5 (20 invocations) and Opus 4.5 (22) in the evening's sessions, all as the project role through the runtime endpoint, CloudTrail and CloudWatch agreeing call for call (`./aws/bedrock-usage.py` `BU-4`) |
| (iii) | Does the invocation carry `vpcEndpointId`? | 4.5, 6.3 |
| (iv) | Is the proxy access log silent on `bedrock-runtime` for the same window? | 4.5's negative control |
| (v) | Does a session reach **no** Anthropic host? | 6.2, and **held a second time, on the wrong image**: a space created by mistake on AWS's SageMaker Distribution — no proxy variables, no managed settings — had something in it — by every sign the Claude Code client — ask for Anthropic's API, and **the DNS Firewall blocked `api.anthropic.com` 46 times** from `10.20.10.101` between 20:58 and 21:32Z on 2026-09-12, that space's lifetime. The attribution is by time, since its interface no longer exists. So the requirement survived the loss of both the image's settings and the proxy: the name never resolved. **False by construction since 2026-09-19** ([log](../../log/log-stage-06e-claude-code-bedrock.md)): the compute plane admits Anthropic's direct API (`TM-04`), a session whose `managed-settings.json` was deleted signed in to an outside account and answered, and what holds a session on Bedrock is `CLAUDE_CODE_USE_BEDROCK` in the image |
| (vi) | What are the three models' `allowed_modes`, on the day they are read? | 7.2 — **and no AWS API carries the field**, so this one is answered from the vendor page or the console, dated |
| (vii) | Is the account's retention mode `none`, and can anyone change it? | **Answered, both halves, 2026-09-12.** `none` in all 17 enabled Regions (decision 16), and no principal in the organization can set it to anything else: `--mode inherit` is refused naming `p-1fp032g8` while `--mode none` still succeeds. `INV-18` is the standing reading and `./aws/bedrock-scope.py`'s `BS-6` the standing check. The residual is the one every SCP has — it does not restrict `Management` |
| (xiii) | Is `mode: none` **enforced**, or only declared? | **Answered by acceptance on 2026-11-22 (decision 11)**: the data-retention page, read that day, says Bedrock blocks a request to a model the account's mode does not allow, with a `ValidationException` on `bedrock-runtime`, and the estate rests on that sentence and its date. **No instrument is left in this estate as built.** No control-plane call shows a retention mode's effect, and the two models the vendor names as retaining read exactly like the scoped three (7.2). 7.2a's invocation was the only instrument, and **since 7.5 the SCP refuses that call before the mode is consulted**, so it measures the SCP. Answerable only with a temporary carve-out in `DenyInvokingModelsThatRetain` for one probe principal (decision 11) |
| (viii) | Does the CloudTrail record carry the prompt? | 4.6 — it must not |
| (ix) | What does one session cost? | 6.4, 8.1 |
| (x) | Does the configuration survive a new space? | **Answered 2026-09-12, by the user.** A new Code Editor space on `default-v0.4.0` (`remote-editor-claude-v4-3rd`, `ml.m7i.xlarge`, `RemoteAccess: ENABLED`) reaches the internet through the proxy and runs a session, and the stranded `remote-editor-claude`, repaired in the portal to version 4, did the same: a Sonnet 4.5 prompt created a Python project, and the picker offered **Default (Opus 4.5), Sonnet 4.5 and Opus 4.5** — exactly `availableModels` plus the `ANTHROPIC_MODEL` default, Haiku being pinned for background work and not selectable by design. Both read the pins from the image, since `/etc/claude-code/` is rebuilt from it at every app start and the earlier hand edit did not survive. **One false negative on the way**: a space created on AWS's `sagemaker-distribution-cpu` by mistake had no proxy variables and no internet and read like a defect in this image, until `describe-app` on the deleted app named the image and `./aws/devenv.py`'s new `DE-5` read all six variables out of `v0.4.0`'s config blob (`dev-env.md` §C7) |
| (xi) | Does `/model` offer exactly the picker set, and `/status` name Bedrock and `us-west-2`? | **`/model` half answered 2026-09-12, by the user**: *Default (Opus 4.5), Sonnet 4.5, Opus 4.5*, exactly `availableModels` plus `ANTHROPIC_MODEL`'s default, with Haiku pinned for background work and not selectable. **`/status` not read** |
| (xii) | Does a background task bill Haiku rather than the primary model? | **Answered 2026-09-12 by timing, across three sessions and two primary models.** Each of the evening's three Haiku invocations is **the first call of a conversation, 1-2 s before the primary's burst**: 21:35:31 before 19 Sonnet calls, 21:57:03 before 13 Opus calls, 22:13:55 before 9 Opus calls — the shape of the session-title call, billed on Haiku. CloudTrail carries no content, so the title itself is not read; the pattern is |

## Decisions

**1 to 7 were taken by the user on 2026-09-11 before execution; 8, 10 and 12 during it**, each on a
reading the stage did not have when it was written. Each is written into the step that owns it; this
table is the index, not the reasoning.

| | Question | Taken |
|---|---|---|
| **1** | Where the assistant runs | **the space** — and *VS Code on the laptop over a remote session* is the same answer, measured rather than inferred (step 1) |
| **2** | Where the model-access form is submitted | **`Sandbox` alone**, not org-wide from Management (2.1) |
| **3** | Whether `availableModels` locks the picker to the pinned models | **yes** — an unpinned model is outside step 2's declared use case and outside step 3's resource scope (5.2) |
| **4** | Which policy document carries the retention denies | **`awsds-org-scp-baseline.json`**, attached at the root, which reaches every account but does not restrict Management — the exception every SCP has (7.5) |
| **5** | Model invocation logging on or off | **off here, and the question moves to Stage 11 step 5.6**, written at the receiving end rather than only at this one (7.4) |
| **7** | Which model carries background work | **Haiku 4.5**, pinned. Without the pin a session that sets `ANTHROPIC_MODEL` runs session titles on **Opus 5** — a defect in this plan's first draft, not an optimisation (5.3) |
| **8** | Where the IAM grant lives | **on the project role, attached by `sandbox/bedrock/`** (2026-09-11, during execution). The blueprint offers no granting lever at all, so a domain-wide floor was never on the table (3.4); the alternative that would have made *which projects* one list puts the caller outside the D13 boundary, and that decided it. Lesson 14's cost is accepted, in the slice and in the runbook's §P |
| **10** | Whether the use-case form is submitted by console or adopted as a Terraform resource | **console** (2026-09-11), and done. The objection that decided it — `form_data` being opaque — **turned out to be false**: the blob is double base64 over flat JSON, so the org-wide form 2.1 defers to could be authored and reviewed field by field (2.5) |
| **12** | Whether the Bedrock endpoints are an optional group or always-on | **always-on** (2026-09-12), in `sandbox/egress`'s `extra_services`. A group is per apply and `make up` without the flag destroys what it created, so a consumer that needs the path in every session cannot live behind one. It makes the ~0.020/h permanent while the slice is up, narrows the optional `bedrock` group to the agent pair, and **changes 4.4's answer**: shared infrastructure cannot carry one consumer's action list (4.1, 4.4). **Reversed 2026-10-09 by the user**: the pair is the optional group `bedrock-base` and the agent pair is `bedrock-agent` (`vpc-egress-v0.16.0`); a session that runs the assistant is `make up ENV=sandbox GROUPS=bedrock-base`, and the Sandbox default set returns to 18 |
| **14** | Which models the scoped set names | **Being replaced by decision 17.** **Opus 4.5, Sonnet 4.5, Haiku 4.5** (2026-09-12), the three proven by invocation. `claude-opus-5` and `claude-sonnet-5` are refused by AWS for this account and no reading exposes that gate (M4, `EXC-08`); the sales contact the refusal names is worth opening in parallel and the two are not exclusive. **The switch costs one model's rate**: Opus 4.5 prices identically to Opus 5, Haiku did not move, Sonnet goes 2.20/11.00 → 3.30/16.50. It lands in four places, which is the same list with the same four consumers — `sandbox/bedrock/`'s `models` map, the managed-settings pins, the endpoint policy (action-scoped only, so unchanged) and 7.5's retention deny; the SCP of decision 15 is a fifth, and `./aws/bedrock-scope.py` `BS-7` is what keeps them in step. **The grant half applied 2026-09-12** (`0 to add, 1 to change`, a new policy version, the attachment untouched, re-plan `No changes`). The pins live in the image, so the rest was a `default-v0.4.0` release and the whole `dev-env.md` §B chain — **done 2026-09-12**: built and pushed by the user (`dev-env` `sha256:ba1b395e…`, 5,453 bytes smaller than `v0.3.0`, which is the shape a four-string edit has), no app to delete, detached, applied for `1 to add, 0 to change, 1 to destroy`, the new version's `ContainerImage` read against the pushed digest, re-attached on both app types from the slice's own output, re-plan `No changes`. **What `v0.3.0` shipped is worth keeping in view**: `ANTHROPIC_MODEL` and both alias pins on `claude-opus-5`/`claude-sonnet-5` with `availableModels` locked to `["opus","sonnet"]` — a picker offering exactly the two models that refuse, which is the symptom the user hit on 2026-09-12 and which two independent things now deny (the commercial gate and decision 15's own `NotResource`) |
| **17** | Moving the scoped set off the 4.5 generation | **Opus 5.5, Sonnet 5.5, Haiku 5.5** (2026-10-11, the user), after AWS Health announced Sonnet 4.5's retirement: `LEGACY` 2026-10-08, public extended access at a provider-set price 2027-01-08, end of life 2027-04-08, and a LEGACY model may refuse an account idle for 15 days (this account called Sonnet 4.5 on 2026-09-12 and then not until the battery's call of 2026-10-17 at about 23:21 UTC, which answered, so the rule had not cut it then). **Taken, and refused by the gate on 2026-11-22**: the three ids have the shape `EXC-08` found refused with every reading green, and decision 15's `NotResource` denies them before the gate is reached, so the order is fixed. (1) The SCP and the grant add the 5.5 six ARNs beside the 4.5 six; the running image still invokes 4.5, and a replace would refuse every space at the first prompt. (2) The user accepts the three agreements (M4): done 2026-11-22, `AVAILABLE` in the three routed Regions by 02:14 UTC. (3) The SCP is applied, and one M6 invocation per model, as the infrastructure user in `Sandbox`, answers the gate: run 2026-11-22, the SCP applied at 02:37:30 and the three refused by the gate at 02:37:50 to 02:37:52, *"… is not available for this account … contact AWS Sales"*, so (4) did not run. (4) Only if all three answer: the grant is applied, and the pins move by a merge request to `dev-env/claude-code/managed-settings.json` in the GitLab project `awsds/dev-env`, released by its pipeline (runbook §I, *Changing the configuration*). (5) The 4.5 six leave the SCP and the grant once no space runs an image version that pins them, since a space keeps the version it was created on. If the gate refuses, (1) is reverted and the 4.5 set stays, its dates read by `bedrock-scope.py` `BS-8`: reverted 2026-11-22 at 03:23:52, the SCP's six 5.5 ARNs removed and the grant never carrying them. Every rate falls (`PRICING.md`): Opus 4.40/22.00, Sonnet 2.20/11.00, Haiku 0.11/0.55. None of the three is on the abuse-detection page's retaining list (read 2026-10-11), so 7.5's deny is unchanged |
| — | The scoped model set | written in `sandbox/bedrock/`'s `models` map and mirrored in the image; **one list with four consumers** (step 3) |

## Still open

| | Question | Waits on |
|---|---|---|
| **6** | Whether D12's budget deferral closes here, and at what threshold | **Taken 2026-11-17 by the user**: yes, the budget's notification at 50, 80 and 100% of the ceiling, with Cost Anomaly Detection beside it (8.3); the ceiling's number is Stage 12 decision due 2's, with 6.4's token volume in view |
| **9** | ~~Whether the `aws-marketplace` pair is needed here~~ | **Closed 2026-09-12 by measurement, and the answer is no.** The agreement the models needed was created with `bedrock:CreateFoundationModelAgreement` by the **infrastructure user**, once per model, at account scope; no `aws-marketplace` action was called and none was refused. The project role invokes against an agreement that already exists, so the vendor's sample pair belongs to the operator's console flow and not to this grant. 3.2's omission stands |
| **15** | What compensates M5's Region exemption | **Applied 2026-09-12**, and exercised. Two statements in `awsds-org-scp-ou-interactive.json` — the OU where the hole was opened, not the root: `DenyBedrockInvocationOutsideTheScopedModels` (a `NotResource` ceiling naming the six ARNs, so the blueprint cannot widen what a project may invoke) and `DenyBedrockReadsOutsideTheRoutedRegions` (the region axis the Control Tower lever has no way to express, bounded by M0's list). `POLICIES.md` carries both rows. The two retention actions are deliberately outside the Region condition — decision 16 declares the mode in every Region, so a Region condition here would forbid the calls that keep it declared; the mode axis guards them instead, in 7.5. The apply read `0 to add, 1 to change, 0 to destroy` — the document alone, 390 → 1,362 bytes — and the deny was **exercised against a before/after control on the same principal**: `amazon.nova-lite-v1:0` answered for `InfrastructureAccess` an hour earlier and is now refused naming `p-tgda7n58`, while `us.anthropic.claude-haiku-4-5-20251001-v1:0` still answers. The battery's rows, in the `ou` phase on `Sandbox Account 1`, ran on 2026-10-17, every one as expected: the first reading of `DenyBedrockReadsOutsideTheRoutedRegions` is `GetUseCaseForModelAccess` refused in `eu-west-1`, naming `p-tgda7n58` |
| **16** | Declaring `mode: none` where a prompt is processed | **Every enabled Region, not the routed three** (2026-09-12, the user). The routed list *is* readable programmatically — M0's `get-inference-profile` — but AWS owns that routing and can add a Region under a pinned model id, so a mode set only where it routes today is a race whose losing side is silent. Measured the same day: `get-account-data-retention` answers in **all 17 enabled Regions**, `inherit` everywhere but `us-west-2`. Declaring `none` in all of them removes the race, makes the invariant checkable without knowing the routing (`INV-18` becomes *every enabled Region reads `none`*), and costs 17 one-time calls. **Order, and it is the reverse of the obvious one:** `bedrock:PutAccountDataRetention` in M5's exemption, then the writes, then 7.5's mode deny **last**. 7.5's condition is `StringNotEquals` on `bedrock:DataRetentionMode` and **a `StringNotEquals` whose key is absent evaluates true**, so if `PutAccountDataRetention` does not publish that key — unverified, and 7.5 says so — attaching it first denies every retention write, `--mode none` included, and strands the Regions that still need one. Attaching it last means that failure arrives with the mode already correct everywhere, and the positive control is that `--mode none` still succeeds afterwards. The standing reading is `./aws/bedrock-scope.py`'s `BS-6`. A Region opted into later starts at `inherit`, so the check enumerates Regions rather than carrying a list. **Done 2026-09-12**, in that order: the write was attempted first as a negative control and refused naming `p-umksvu5a`, the Control Tower document on `Interactive` (`aws-guardrails-fzqpfF`, the same policy [D37](../decisions/D37-nested-ou-inheritance.md) recorded in Stage 1c); the user added the sixth `NotAction`, verified by reading the document rather than by re-attempting the call — `describe-policy` answers from `Identity` and the count went 91 → 92; then 17 writes, 17 of 17 reading `none` with `updatedAt` between 15:31:45Z and 15:32:02Z, and `BS-6` green. **What is now owed is 7.5**, and it stopped being optional: the exemption removed the Region ceiling from the write, so any principal in the OU can set the mode anywhere, including back to `inherit` |
| **11** | Whether to run 7.2a's Fable probe, the only negative control `mode: none` can have | **Changed by 7.5 on 2026-09-12.** The probe as written now reads `DenyInvokingModelsThatRetain`, not the mode, so running it proves nothing new. The decision is now **whether to carve one probe principal out of that statement for one sitting** and invoke `us.anthropic.claude-fable-5` as it — a refusal naming the retention mode proves the setting enforced, a success is a finding of the first order — **or accept the vendor's sentence** and record the acceptance with its date. Recommended: the carve-out, since it is one condition added and removed in the same sitting and the requirement rests on this answer. **Taken 2026-11-22 by the user: accept the vendor's sentence.** The data-retention page, read that day, says Bedrock blocks a request to a model the account's mode does not allow, with a `ValidationException` on `bedrock-runtime`. No probe runs, and (xiii) rests on that sentence and its date |
| **13** | Whether the `bedrock` control-plane endpoint carries an action scope too | **taken by Claude on 2026-09-12 under a stated assumption, and not reviewed by the user.** Only `bedrock-runtime` is scoped. The argument is that the control plane's API surface is long, growing, and called by the SMUS blueprints for things an assistant never does, so a list written for one consumer silently refuses the other. The cost of that choice is named in 4.4: `PutModelInvocationLoggingConfiguration` still traverses its door, and nothing else covers it until Stage 11 **Evidence for the review, read 2026-09-12** over three days of `bedrock.amazonaws.com` in Sandbox: **the only action that traversed the control-plane endpoint was `ListInferenceProfiles`, by the project role** — 16 calls across two `make up`s, the client at startup. Nothing else used it: every other control-plane call came without an endpoint, from an operator's laptop or from AWS Config. **So the assumption behind this decision — that SMUS blueprints call the control plane through this endpoint — is not observed; but none of the six `AmazonBedrock*` blueprints has been used, so it is unexercised rather than refuted.** A scope of `bedrock:ListInferenceProfiles` would have broken nothing measured so far. **Re-read 2026-10-17 over five weeks, the same answer**: 23 `ListInferenceProfiles` by the project role over four endpoint ids are still the only calls through the door, no blueprint role appears, and no invocation has reached Bedrock since 2026-09-12 ([log](../../log/log-stage-06e-claude-code-bedrock.md)). **Reviewed and kept 2026-11-22 by the user.** The premise is now exercised, and it does not hold: from 2026-10-17 to 2026-11-22, 8,538 `bedrock.amazonaws.com` events and none through an endpoint of this account (`SUP-426`), while Stage 17 used the Unified Studio Bedrock features, whose control-plane calls came from `datazone.amazonaws.com` or from the portal in the browser. What keeps `Action = "*"` is the layer: an endpoint policy binds only the calls that leave the VPC, so `PutModelInvocationLoggingConfiguration` from a laptop or the console never meets it. Its control is an SCP, handed to [Stage 11](stage-11-dlp.md) decision 11 |
| — | Whether the assistant fits the USD 50 ceiling | one real session (6.4, 8.1), after D12's revision: the estate passed the ceiling without it, 53.31 USD in August and 74.48 in September from the accounts with a profile ([Stage 12](stage-12-observability-finops.md) 4.2, read 2026-10-18), and the trigger that re-opens D12 is the user's |

## What the documentation changed

Each row corrected something a plan written from familiarity would have got wrong.

| Read | What it corrected |
|---|---|
| `inferenceTypesSupported ["INFERENCE_PROFILE"]` (0.1) | there is no on-demand Opus 5; a request naming `anthropic.claude-opus-5` fails |
| the profile's three model ARNs (0.2) | the estate's first resource that cannot be pinned to `us-west-2` |
| `AmazonBedrockFoundationModels` (0.4) | `docs/PRICING.md` §5 had read the wrong offer file since 2026-08-21, which is why its Claude rows are legacy SKUs |
| *"Access is granted immediately after submission"* | the form is a declaration, not an approval queue — nothing waits on AWS |
| the abuse-detection page's model list | ZDR is Bedrock's default and the exceptions are **per model**, so the answer to the requirement is a measurement (7.2), not a property of the service |
| `InvokeModel*` logged as a **management event** | attribution arrives for free on the existing organization trail, with no data-event charge and no prompt content |
| the background model on Bedrock (5.3) | two sentences that together caught a defect: background work runs on **the default Sonnet** rather than a Haiku, **and a session that sets `ANTHROPIC_MODEL` runs it on that model instead** — so the draft's own config would have billed session titles at the Opus rate. `ANTHROPIC_DEFAULT_HAIKU_MODEL` is the only key that moves it |
| `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` vs the survey | metrics, error reports and `/feedback` are already off on Bedrock; the session-quality survey is **not**, and is the only Anthropic-bound traffic left to close |
| `skipWebFetchPreflight` | the WebFetch hostname check calls `api.anthropic.com` **regardless of provider** and is not covered by the variable above |
| `/etc/claude-code/managed-settings.json` | the configuration has a home that a user cannot override and the image can write — 6d decision 8's shape, with a file made for it |
| `AWS_BEARER_TOKEN_BEDROCK` | a long-lived credential, refused by principle 2 before it is weighed (5.1) |

**Added 2026-09-11, from the readings rather than from a page.** Each corrected something this file
asserted before it was measured.

| Read | What it corrected |
|---|---|
| the project role's three managed policies against the two target ARNs (3.1) | *"this step may be empty"* — it is not. Every `InvokeModel*` allow lands on `foundation-model/*`, none on the system profile, and `ListInferenceProfiles` is granted nowhere |
| `{"mode": "inherit"}` and the enum's own wording (7.2) | the account has **declared nothing**, so 7.5 needs the call that sets `none` before the deny that freezes it |
| no shape matching `allowed` in eight `bedrock*` service models (7.2) | the step's load-bearing reading has **no control-plane route**, which this file gave it |
| nine `aws_bedrock_*` resources and 29 registry types (7.5a) | the retention mode is a hand-managed account setting, and the **use-case form is a Terraform resource** whose single field is an opaque blob (2.5) |
| `glue:GetDatabases` as a negative control (3.1a) | `simulate-principal-policy` reads the organization layer only when its context names `aws:RequestedRegion`, which the first run omitted (Stage 11, 2026-10-18), and `simulate-custom-policy` caps a policy at 2,000 characters, so the identity layer cannot be isolated |
| `bedrock:DataRetentionMode` accepted, a bogus key rejected (7.5) | the condition key 7.5 rests on exists, measured with the instrument's own negative control |
| `get-inference-profile` on all three (0.2) | the residency exception of 7.3 is the **set's**, not Opus 5's |
| `list-foundation-model-agreement-offers` (0.4) | the rates hold against a second source, and a batch tier exists on the `us.` profile too |

---

*Stage index: [`docs/plan/stages/INDEX.md`](INDEX.md) · Plan core:
[`GENERAL_PLAN.md`](../../GENERAL_PLAN.md) · The channel this runs inside:
[`remote-ide.md`](../runbooks/remote-ide.md)*
