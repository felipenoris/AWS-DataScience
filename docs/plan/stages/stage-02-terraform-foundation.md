# Stage 2 — Terraform foundation

| | |
|---|---|
| **Status** | **Done 2026-08-16** ([log](../../log/log-stage-02-terraform-foundation.md)). The stage left a state bucket in every Terraform-managed account, locked natively by S3, with `production/bootstrap/` holding D36's second key (3.4); the version pin and a three-platform lock file in every slice; the `pre-commit`/`tflint`/`checkov` gate and the checks behind `make check` and `make check-ou` (step 9, 3.5, 8.1); the Organizations policy delegation into Identity, narrowed to the `InfrastructureAccess` role (5.0, 5.1, 5.1a, INT-20); `identity/sso/` with the six persona permission sets written and `InfrastructureAccess` imported; `identity/org-policies/` with the ten documents and their ten attachments imported, no `content` diff; and D11's `make up`/`down`/`status` over a layer table, proven on a throwaway `[E]` slice (the Validation). Step 7 moved to Stage 3 step 1.1a. Later stages changed what it left: Stage 6b turned `development/` into `staging/` on `awsds-staging-tfstate`, and Stage 12 decisions due 5 and 6 turned the state keys' rotation off, moved the buckets' default encryption to `aws/s3` and, at step 11.3.3 on 2026-12-04, scheduled the five account state keys' deletion, D36's `-tfstate-pki` staying (2.1, 3.4). Left open: verification (i)'s second half; decision 4's boundary object, deferred to Stage 3, which no set carries |
| **Prerequisites** | Stages 1a, 1b, 1c and 1d (the landing zone closed 2026-08-15). `Staging` was unvended when the stage ran, so 3.2 skipped its bootstrap slice and step 5 its assignments; Stage 6b made the account by renaming Development |
| **Consumes** | [D3](../decisions/D03-terraform-state.md), [D10](../decisions/D10-identity-center-delegation.md), [D11](../decisions/D11-lab-lifecycle.md), [D16](../decisions/D16-break-glass.md), [D23](../decisions/D23-ou-structure.md), [D27](../decisions/D27-catalog-maintenance.md), [D30](../decisions/D30-scp-recovery.md) *(reverted; its surviving consequence is step 5's rationale)*, [D32](../decisions/D32-account-factory-sso-user.md), [D33](../decisions/D33-control-tower-admin-user.md), [D34](../decisions/D34-account-vending.md), [D35](../decisions/D35-sandbox-cardinality.md), [D36](../decisions/D36-internal-pki.md), [D37](../decisions/D37-nested-ou-inheritance.md) *(5.3/9.3 — `Sandboxes` carries nothing)* — plus, for step 5's six permission sets, the design of record in [Stage 1b step 3](stage-01b-identity-and-controls.md) and the decisions it lists (D14, D18-D22, D31): written here, specified there |
| **Proves** | [INT-20](../integrations.md) — the Organizations policy delegation into the Identity account, which step 5 assumes and no earlier stage creates |

*Read with [`docs/plan/conventions.md`](../conventions.md) (naming, layout, `[P]`/`[D]`/`[E]`, Terraform and IAM rules).*

---

**Objective:** the repository provisions infrastructure reproducibly, and the policy set Stage 1c typed
into a console has a diff, a review and a rollback. Everything built here is `[P]` (D11), out of
`make down`'s reach.

## What this stage leaves outside Terraform

Seven artefacts Stages 1b-1d produced by hand stay out of code. The first four cannot be in it (wrong
account, or Control Tower's object); the last three must not be (the identity seam, a setting
hand-managed by decision, a document that must not persist). `conventions.md` admits
`ManagedBy=console` only for a resource this table names.

| Artefact | Where it lives | Why it stays out |
|---|---|---|
| The org-trail metric filter and the group-membership alarm (1b step 8.3) | **Management** | Terraform never holds Management credentials, and Management has no state bucket |
| The organization-level Access Analyzer (1b step 8.2) | **Audit** | Audit is not a Terraform-managed account: no bootstrap, no profile, no state |
| Object Lock on the organization CloudTrail bucket `aws-controltower-cloudtrail-logs-*` (1d step 9, `INV-14`) | **Log Archive** | The same, and the bucket is Control Tower's: managing it from Terraform is landing-zone drift |
| The Control Tower **controls**: the Region deny and the two root controls (1c step 7.7) | the landing zone | Controls, not policies. If ever coded, the resource is `aws_controltower_control` (5.4) |
| The project's **users** and **groups** (1b step 2) | the Identity Center directory | People, not entitlements; in a real deployment they arrive over SCIM from the corporate IdP (`conventions.md`, "The identity seam") |
| **Account-level S3 Block Public Access** (1c step 7.4) | each member account | Hand-managed by decision. 1c step 7.5's SCP deny carves out `InfrastructureAccess`, the principal every slice applies as, so the enforcement is 9.1's repository scan |
| **`org-policies/canary/`**, the documents the SCP battery attaches to prove a deny fires | `Policy Canary`, during a battery run only | Attached and detached in one sitting (`conventions.md`, the naming exception); a resource would make it persist. The configuration reads `policies/*.json`, never the parent folder |

`Policy Canary` and Management get no state bucket.

---

## Steps

### 1. Replace the placeholder tree

1. The empty `terraform/` folder was already gone on 2026-08-15: git does not track empty directories.
2. `terraform-live/` and `terraform-modules/` follow [`docs/plan/conventions.md`](../conventions.md) §6, the
   authoritative layout; `terraform-live/identity/org-policies/` already held 1c's documents.
3. **The pin.** Every slice's `versions.tf` carries `required_version = "~> 1.15"` and `hashicorp/aws`
   `~> 6.60` (6.60.0 in the lock on 2026-08-15), because verifications (ii) and (iv) are phrased "in the
   pinned provider version". [`scripts/check-provider-locks.py`](../../../scripts/check-provider-locks.py)
   compares each slice's constraints with `sandbox/foundation`'s.

### 2. The first bootstrap slice: `terraform-live/sandbox/bootstrap/`

The project's first `terraform apply`, 2026-08-15, as `awsds-infra-sandbox-1`.

**2.1 — What the slice contains.** One state bucket and the key that encrypts it, nothing else:
`alias/awsds-<env>-tfstate` (30-day deletion window) and the bucket `awsds-<env>-tfstate`, versioned,
SSE-KMS with S3 Bucket Keys, Block Public Access on all four flags, a TLS-only bucket policy
(`DenyInsecureTransport`), noncurrent versions expired at 90 days with a 7-day abort for incomplete
multipart uploads (decision 3), `prevent_destroy` and `force_destroy = false` (`conventions.md` §5.1
rule 1). The provider block, the shape every slice copies, takes `region` from the generated tfvars
(2.6) and carries the five mandatory tags of `conventions.md` as `default_tags`, because 1c's tag SCP
names `ec2:RunInstances` alone and nothing else stops an untagged resource. Stage 12 changed the slice
([`bootstrap/main.tf`](../../../terraform-live/sandbox/bootstrap/main.tf)): rotation went off (decision
due 5); the default encryption is the AWS managed key `aws/s3` (decision due 6), and the account key
left at step 11.3.3 on 2026-12-04, `PendingDeletion` to 2027-01-03, after step 11.3 had rewritten the
current objects; and the bucket policy's `DenyObjectsToAllButTheStateRoles` decides who reads the state.

**2.2 — The two-phase apply, the documented chicken-and-egg exception.** Phase 1 applies with local
state and creates the bucket and the key. Phase 2 uncomments `backend.tf`, runs
`terraform init -backend-config=backend.hcl -migrate-state` and deletes the local `terraform.tfstate`
and its backup, which `.gitignore` covered before phase 1 (6.2). The bucket holds its own state, so
destroying it is the reverse two-phase operation, which is what `prevent_destroy` states. The commands
are in each `bootstrap/backend.tf`.

**2.3 — Bootstrap consumes no module.** A module is consumed by git tag, which cannot exist before the
module does, and bootstrap is the slice every other slice depends on, so a module dependency would be a
cycle. The slice stays plain resources; 3.5 guards the copies.

**2.4 — Which KMS key this is.** The state key lives in `bootstrap/`, not in `foundation/`:
`foundation/` does not exist at bootstrap time, and its keys are the account's general-purpose keys for
data and logs, a separate object, so "who may read the state" and "who may read the data" stay separate
questions (the D31/D36 reasoning). The key policy delegates to the account's IAM, the shape
`terraform-modules/kms-key` copies. The audit-granularity cost of S3 Bucket Keys is 2.7. No account state
key exists since Stage 12 step 11.3.3 (2026-12-04): the buckets encrypt under `aws/s3`, and D36's PKI key
(3.4) is the one state key left.

**2.5 — The backend block, the one place the no-region-literals rule cannot apply.** A `backend` block
cannot interpolate variables, so each slice keeps an empty `backend "s3" {}` in `backend.tf` (partial
configuration) and the literals in a generated, gitignored `backend.hcl`: `bucket`, `key`
(`<account>/<slice>/terraform.tfstate`: one state file per slice, one bucket per account, D3), `region`
and `use_lockfile = true`, native S3 locking with no DynamoDB table (D3). Since Stage 12 decision due 6
the file names a `kms_key_id` for `production/pki/` alone. `./scripts/gen-backend-hcl.py <account>
<slice>` writes it from `scripts/tfhygiene/backend.py`, and `slices.py` calls the generator rather than
holding a second copy. `backend.hcl` is not a `.tf` file, so 9.1's scan does not read it. Two concurrent
plans proved the lock on 2026-08-15: the second failed on the held lock.

**2.6 — The second generated file, `terraform.auto.tfvars`.** The provider's `region` may not be a
literal either (9.1), and 3.3 forbids hardcoding `sandbox`, so `region`, the `<env>` name token and the
`Environment` tag value arrive as variables with no default from a generated, gitignored
`terraform.auto.tfvars`: `./scripts/gen-tfvars.py <account> <slice>`, written from the same table in
`scripts/tfhygiene/backend.py`, so the region the backend records and the region the provider uses
cannot disagree (Lesson 14).

**2.7 — What the `kms:Decrypt` record contains, measured 2026-08-16.** S3 calls KMS through a forward
access session under the caller's identity (`invokedBy: fas.s3.amazonaws.com`), so every read of a state
object leaves a `Decrypt` event naming who and when; KMS never logs the plaintext (`GenerateDataKey`'s
response is `null`). With S3 Bucket Keys the encryption context is the bucket
(`"aws:s3:arn": "arn:aws:s3:::awsds-sandbox-tfstate"`), not the object, so the trail says "something in
this bucket was decrypted", never which slice's state; S3 data events would close that and are Stage
11's. D36's alarm survives the coarsening: it is scoped to the PKI state key, which encrypts one file.
`bootstrap/main.tf` carries the measurement beside the setting.

### 3. The remaining bootstrap slices

One state bucket per Terraform-managed account, no shared state across environments (D3).

**3.1 — Created 2026-08-15:** `development/`, `data-governance/`, `production/` and `identity/`, beside
`sandbox/`.

**3.2 — `staging/bootstrap/` was skipped while the account was unvended** (Stage 1a's deferred vend,
waiting on the account-cap increase `aws/cloudshell/management-quotas.sh` reads). The account was never
vended: [Stage 6b](stage-06b-development-becomes-staging.md) renamed Development into Staging, created
`awsds-staging-tfstate`, migrated every surviving slice into it and destroyed `awsds-dev-tfstate`.

**3.3 — `sandbox/bootstrap/` is per business unit (D35), and N is 1.** Nothing in a bootstrap slice
names *the* sandbox: names arrive as variables (2.6), and the per-unit naming is
[open question 10](../open-questions.md)'s.

**3.4 — `production/pki/` keeps its state under its own key (D36).** D36 puts the CA's root private key
in a state file, so "who can read Production state" and "who can mint a certificate for any internal
name" must be different permissions. The `pki/` slice cannot create that key: a backend is configured at
`init`, before the slice has applied (2.2's chicken-and-egg again). So `production/bootstrap/` created
two keys, `alias/awsds-prod-tfstate` and `alias/awsds-prod-tfstate-pki`
([`pki-key.tf`](../../../terraform-live/production/bootstrap/pki-key.tf)), the first gone since Stage 12
step 11.3.3 (2026-12-04), and `production/pki/backend.hcl` names the second; a per-object SSE-KMS key overrides the bucket default
(verification (i)). D36's `kms:Decrypt` alarm hangs on the PKI key, which is meaningful because that key
encrypts nothing else.

**3.5 — The bootstrap slices are one slice, copied, and the copy has a check.**
[`./scripts/check-bootstrap-parity.py`](../../../scripts/check-bootstrap-parity.py), in `make check` and
the commit gate, requires `main.tf`, `variables.tf`, `outputs.tf`, `providers.tf`, `versions.tf` and
`.terraform.lock.hcl` to be byte-identical across every `terraform-live/*/bootstrap/`. The legitimate
differences live in files of their own: `backend.tf`, compared with the comment markers stripped
because an unmigrated slice must not declare a backend (2.2), and `production/bootstrap/pki-key.tf`,
allow-listed by name and carrying a `precondition` on `var.env == "prod"`, so a copy into another
account fails the plan. The generated `backend.hcl` and `terraform.auto.tfvars` are outside the
comparison; their generators keep them honest from one table (2.6).

**3.6 — One apply per account, each the two-phase sequence of 2.2**, run 2026-08-15 as the infrastructure
user through `InfrastructureAccess` (`awsds-infra-dev`, `awsds-infra-data`, `awsds-infra-prod`,
`awsds-infra-identity`), `AWS_PROFILE` set on each command (Lesson 25). The applies are independent and
their order a convenience. `./aws/tf-backends.py` is the read-back: one state bucket per controlled
account, and Production alone showing the two keys of 3.4.

### 4. Backends for every other slice

Only `bootstrap/` migrates. Every other slice declares its backend from its first `init` and never holds
local state.

### 5. `terraform-live/identity/` — where the entitlement plane acquires an owner

The six persona permission sets were written here from the design of record in Stage 1b step 3, never
typed into a console; `InfrastructureAccess` (1b step 3) and the whole `org-policies/` set (1c step 7)
were imported. Both halves now have a diff, a review and a rollback. The policy half needs it most: since
D30 was reverted no principal in a governed account can work around a mistake in it, and the Management
root is the whole recovery path (D16).

**The identity plane is two slices** (layout: `conventions.md` §6):

| | `identity/sso/` | `identity/org-policies/` |
|---|---|---|
| **Holds** | permission sets, their policies, group→account assignments | SCPs, RCPs, the tag policy, the declarative policy |
| **Leaves out** | users and groups (the identity seam) | the Control Tower controls (5.4) |
| **Got there by** | six sets written, `InfrastructureAccess` imported | import |
| **Reached through** | the Identity Center delegated administrator (1b step 1) | the Organizations resource-based delegation policy (5.1, INT-20) |
| **D34's rule** | grants are enumerated | the floor is discovered |
| **A mistake costs** | a person cannot sign in | the organization can be locked out of itself |

The split follows from the table: the two delegations are granted by different mechanisms and fail
independently, D34 gives them opposite rules (one slice would invite the discovered form into
assignments), and only an `org-policies/` apply can deny the organization its own repair path. Both
apply as `awsds-infra-identity` and keep their state in the Identity bucket under separate keys, with no
`terraform_remote_state` between them. `sso/` reads `data.aws_organizations_organization`, the only way
to turn an authored account name into the id an assignment needs while ids stay out of tracked files: a
read, not an owned object. Measured 2026-08-16: `org-policies/` state holds no `aws_ssoadmin_*`, and
`sso/`'s only `aws_organizations_*` entry is that data source.

**5.0 — The reachability preflight: can the delegation manage a root-attached document?** Six of the ten
documents sit on the organization root (`awsds-org-scp-baseline`, `awsds-org-scp-perimeter`,
`awsds-org-scp-tag-enforcement`, `awsds-org-rcp-perimeter`, `awsds-org-tag-policy`,
`awsds-org-declarative-ec2`) and four on an OU (`awsds-org-scp-ou-workloads`, `-identity`,
`-interactive`, `-data`), so the answer decided the slice's scope. Four readings from
`awsds-infra-identity`, 2026-08-15:

1. Before 5.1, `organizations describe-resource-policy` answered `ResourcePolicyNotFoundException`, which
   tells "no delegation" apart from "denied" (Lesson 13).
2. After 5.1, `describe-policy` answered on root-attached and OU-attached documents. A read proves
   nothing about management: Organizations reads answer from Identity with no delegation at all (1c
   verification (x)).
3. After 5.1, the decisive write: `organizations update-policy --content file://…` on
   `awsds-org-tag-policy`, root-attached and unenforced, fed its own content read back through
   `describe-policy --query 'Policy.Content' --output text`, so the call measured the delegation and
   edited nothing. It succeeded: INT-20 was answered, and `org-policies/` holds all ten documents. The
   write has to come from the delegate; from Management it succeeds anyway and proves nothing.
4. `UpdatePolicy` authorizes against the policy ARN alone, so reading 3 left the delegation's target
   entries unexercised. `attach-policy` on already-attached pairs (the tag policy on the root, then a
   per-OU pair, each read as attached first, since against an unattached pair the call attaches)
   answered `DuplicatePolicyAttachmentException`, and the same call from `awsds-policy-canary`, which
   holds no delegation, answered `AccessDeniedException`: authorization runs before the duplicate check,
   so both readings are evidence (`SUP-027`, Lesson 26). The `account/o-<org>/*` entry stays unexercised:
   nothing is attached to an account, so it is an over-grant nothing needs.

Had root reach been refused with OU reach allowed, the slice would hold the four per-OU documents and the six
on the root would stay console-managed: a scope decision, not a defect, and what a failed `DEL-6` means
(`./aws/org-delegation.py`). 9.2 keeps all ten in scope by reading `policies/*.json`.

**5.1 — The Organizations policy delegation.** Permission sets reach Identity through the Identity Center
delegated administrator; SCPs, RCPs, tag and declarative policies are Organizations objects that by
default only Management can touch. The delegation is a resource-based policy on the organization
(`organizations:PutResourcePolicy`, not `register-delegated-administrator`) naming the Identity account,
applied 2026-08-15 by `AWS Control Tower Admin` / `AWSAdministratorAccess` on Management (console:
**Settings** → *Delegated administrator for AWS Organizations* → *Delegate*). Its statements, its
`Resource` classes (the root, the wildcard OU form, the account wildcard and the four policy-type ARNs),
the `StringLikeIfExists` type condition, the separate tagging statement and the exclusions are indexed in
[`POLICIES.md`](../../../terraform-live/identity/org-policies/POLICIES.md), "The organization delegation
policy"; the platform rules behind them are `SUP-030`. The identity half holds because
`InfrastructureAccess` carries `AdministratorAccess` and `CT.MULTISERVICE.PV.1` keeps `organizations:*` in
its `NotAction` (vii). `./aws/org-delegation.py` reads the document: `DEL-8` fails a type condition
without `IfExists` and `DEL-9` a `Resource` list without the policy-type ARN class, either of which
denies every write and reads like "the delegation cannot reach the root". AWS publishes the delegable
actions as a closed list, the first thing to check before widening the grant. The delegation reaches
Control Tower's own guardrail SCPs; its blast radius and what watches it are in `POLICIES.md` and
[`docs/ORGANIZATION.md`](../../ORGANIZATION.md), "Identity Account".

**5.1a — Narrowing the delegation to one role**, from [open question 11](../open-questions.md). The
delegation's `Principal` is the Identity account, and on 2026-08-15 it also reached
`AWSOrganizationsFullAccess` → `AWSControlTowerAdmins`, which Control Tower assigns into every vended
account: the duplicate `AttachPolicy` answered `DuplicatePolicyAttachmentException` from Identity as
`AWS Control Tower Admin` and `AccessDenied` from Development, now Staging, as the same user and set. The
two write statements, and not the navigation one, gained

```json
"ArnLike": {
  "aws:PrincipalArn": "arn:aws:iam::*:role/aws-reserved/sso.amazonaws.com/*AWSReservedSSO_InfrastructureAccess_*"
}
```

with the wildcard account and suffix of 1c decision 7, because Identity Center mints the role suffix per
account. Removing the assignment instead would close one instance that the same human walks around, and
Control Tower re-creates landing-zone assignments; the account-wide principal is the durable half,
reaching any persona set or pipeline role later placed in Identity. The amended document was generated
from the live one (`describe-resource-policy` into untracked `aws/output/delegation-live.json`, also the
rollback copy; the `ArnLike` blocks added by program; a diff asserting nothing else changed) and accepted
on the first paste on 2026-08-16, the stage's second Management act. `DEL-10` turned from red to `pass`,
and verification (ix) answered. Two costs stand: the condition is a second place a principal is
enumerated, so anything else that must write an organization policy has to be added here (Lesson 14),
and a wrong condition stops every write, with the Management console as the repair (D16).

**5.2 — What is written, what is imported, and what is neither.**

| Object | How it got into state | Left alone |
|---|---|---|
| The six persona permission sets and their inline policies (design of record: 1b step 3.1-3.7) | **Written**: `aws_ssoadmin_permission_set` + `aws_ssoadmin_permission_set_inline_policy` | — |
| Their group→account assignments | **Written**, enumerated one by one (5.3), the group resolved by display name through `data.aws_identitystore_group` | — |
| `InfrastructureAccess` and its assignments (1b step 3) | **Imported**: it is the credential the apply runs as | `AWSAdministratorAccess` and every Control Tower set: editing them is landing-zone drift (D10) |
| The project's groups and users (1b step 2) | **Neither**: directory objects, outside every state file | Control Tower's groups |
| The Account Factory direct assignments (D32, 1b steps 3.8 and 5.1) | **Neither** | — |
| The root SCPs (1c step 7.5), the per-OU SCPs (7.6), the RCP, the tag policy and the declarative EC2 policy (7.8) | **Imported** | The Control Tower controls (7.7), see 5.4 |

- **Users and groups stay out** (`conventions.md`, "The identity seam"): an assignment is an entitlement
  fixed by the design, a membership is a person. An assignment resolves its group by display name, never
  by GUID, because a replaced directory re-creates the groups with new ids.
- **Leaving `AWSAdministratorAccess` alone is enforced**: a permission set provisioned into Management
  cannot be altered from Identity, by 1b step 5.1's deny on the permission set ARN.
- **The sets carry no permissions boundary** (decision 4). The two carve-outs of 1c's ceiling,
  `DenyAccountBpaChangeExceptInfrastructure` (an ARN pattern on the `InfrastructureAccess` role) and
  `DenyCatalogMaintenanceRunsExceptMaintenanceRole` (one role, D27), would pass to whoever mints a role
  under that pattern or rewrites the exempted role's trust policy. Whether IAM admits a role created under
  `/aws-reserved/` at all is unmeasured: one `create-role` in `Policy Canary` answers it, and the answer says
  only whether the first deny is load-bearing. Every set denies both through the
  shared fragment [`policies-shared.tf`](../../../terraform-live/identity/sso/policies-shared.tf), written
  once and composed into all six (Lesson 14); its `DenyIamPrincipalMutation` is on `*` rather than the
  `/aws-reserved/` path, because a path-scoped ARN would need the wildcard account 9.2 refuses.
- **An inline policy has a size cap**: `DataScientistAccess` reached it first, and the way out is a
  customer-managed policy ([`identity/sso/README.md`](../../../terraform-live/identity/sso/README.md), "The
  size discipline").
- **`aws_s3_account_public_access_block` is never declared in any slice**: the setting is hand-managed
  (1c step 7.4), and 1c step 7.5's SCP deny carves out `InfrastructureAccess`, so an apply touching it
  would succeed. 9.1 is the only enforcement.

**5.3 — An OU or account created later is covered without anybody remembering (D34).** Nothing here
declares an account or an OU, so a vend cannot make state inconsistent; the risk is a new OU with no
attachment, or a new account outside an enumerated grant, with `plan` reporting `No changes`. The rule:
the floor is discovered, the grants are enumerated, and the slice split runs along that seam.

1. **The floor is inherited from the root.** Everything that must cover everything is attached to the
   organization root, so a new OU or account inherits it with no attachment to create. The per-OU
   documents cannot be discovered: each OU has its own, and `Policy Test`, `Security` and `Sandboxes`
   (by D37) carry none, so a `for_each` over the discovered OUs would reverse D37 on `Sandboxes` with
   `plan` reading like ordinary coverage. A rule written as "cover everything" meets a decision written
   as "this one is deliberately empty", and the rule wins silently. The OU→document map is therefore
   authored, by name, in
   [`attachments.json`](../../../terraform-live/identity/org-policies/attachments.json), with the reason
   each empty OU is empty; the slice's `for_each` and 9.3's check read the same file.
2. **Assignments are enumerated in `sso/`**, written out one by one, because an account silently
   acquiring `DataScientistAccess` on the next apply is the failure the design prevents.
3. **The OU tree is two levels deep** (D23: `Sandboxes` under `Interactive`).
   `aws_organizations_organizational_units` returns one parent's children;
   `aws_organizations_organizational_unit_descendant_organizational_units`, given the root id, recurses
   (iv). It feeds the check, not the attachments, so a wrong answer under-reports rather than attaches.
   `data.aws_organizations_organization.this.accounts` is already flat: depth is an OU problem only.
4. **An OU in neither of the map's lists fails 9.3**, and the `for_each` keys come from the authored
   names, so a new OU re-creates no attachment (v).

**5.4 — What is deliberately not imported: the region restriction.** It is Control Tower's Region deny
control (1c step 7.7), and the SCP implementing it is generated and owned by the landing zone; importing
it would put Terraform and Control Tower in a fight over one object. If it is ever coded, the resource
is **`aws_controltower_control`**, the control and not the policy it emits.

**5.5 — An import is faithful when the next `plan` is empty.** The gate applies to the imported objects
(`InfrastructureAccess` and its assignments, everything in `org-policies/`); the written sets plan
creations. 1c wrote every document as a tracked template in `policies/*.json` and pasted `render.py`'s
rendering, so the import compares the same template substituted the same way. `sso/` came first, where
the worst failure is a sign-in, then `org-policies/`. On 2026-08-16 `sso/` imported seven objects at
`0 to change` and created 22; `org-policies/` imported ten documents and ten attachments and created
none, planning `0 to add, 10 to change, 0 to destroy` (tags and four descriptions) with no `content` or
`type` diff, while the live documents kept 1c's console bytes. Both second plans read `No changes`.

**5.5a — Three mechanical facts, each a place an import silently produces a diff.**

(i) The tracked documents are templates whose angle-bracket placeholders `templatefile()` does not
substitute: `<ORG_ID>` (the RCP and the perimeter SCP), `<ORG_PATH_DATA>` in the root-attached baseline
(`DenyDataZoneDomainOutsideDataOu`) and `<ACCOUNT_ID_DATA>` in the `Data` document. The configuration
reads the same file and substitutes explicitly (decision 5):

```
jsonencode(jsondecode(replace(file("policies/awsds-org-scp-perimeter.json"), "<ORG_ID>", data.aws_organizations_organization.this.id)))
```

The `jsonencode(jsondecode(…))` wrapper normalises both sides. The provider compares decoded values,
which is why a one-element `Action` array had to become a scalar (viii, `SUP-307`).

(ii) `<ACCOUNT_ID_DATA>` is derived from the `Data` OU, which holds one account: never a literal
(`aws/INDEX.md` rule 1), never resolved by account name (1d step 9: `Log Archive` resolves as
`Log Archive Account`). `<ORG_PATH_DATA>` renders as `<org-id>/<root-id>/<Data-OU-id>/`, what `render.py`
computes.

(iii) `./aws/import-ids.py` emits every import id, none typed by hand (decision 6); the `aws_ssoadmin_*`
ids are comma-separated where the Organizations attachment id is `<target_id>:<policy_id>`. An import
into a `for_each` resource needs exactly the key the configuration computes: import one, `plan`, then the
rest, because a wrong key does not error, it plans a create beside an orphan.

**5.6 — The fallback, not needed.** Had 5.1 failed, `identity/sso/` would have landed alone and
`org-policies/` would have stayed an empty slice with a `README.md` naming INT-20.

### 6. Repository hygiene

**6.1 — The tooling.** Installed 2026-08-15 and listed in `CLAUDE.md`: `pre-commit` and `checkov` through
`uv tool install`, `tflint` by release download. `tflint`'s rulesets are plugins fetched on demand, so a
fresh clone runs `tflint --init` against `.tflint.hcl` before the first scan; the file's header says so.

**6.2 — `.gitignore`** covers `.terraform/`, `*.tfstate` and `*.tfstate.*` (2.2's local bootstrap state,
which carries account ids and ARNs, in a public repository), `crash.log`, `backend.hcl` and the generated
tfvars, and was in place before 2.2's phase 1. `.terraform.lock.hcl` is committed in `terraform-live/`
(6.3).

**6.3 — Every committed lock file carries three platforms**: `darwin_arm64` for the laptop, `linux_amd64`
for the offline gates (Stage 8 step 6.2, GitHub Actions on `ubuntu-24.04`), and `linux_arm64`, which serves
no job: the GitLab runners are x86_64 and, since release F, no pipeline job runs Terraform. A lock from one
platform fails `init` on another with a checksum error that reads like a supply-chain attack.
`terraform providers lock -platform=darwin_arm64 -platform=linux_amd64 -platform=linux_arm64` runs in each
slice whose providers change; a slice with the same constraints can take a copy, since the lock depends only
on the constraints and the platform list. `scripts/check-provider-locks.py` enforces the three platforms and
accepts a locked version that differs between slices. `TF_PLUGIN_CACHE_DIR` is exported first, or
`terraform_validate` downloads the provider once per slice.

**6.4 — `pre-commit`** runs `terraform fmt`, `terraform validate` and `tflint` (`.pre-commit-config.yaml`,
`.tflint.hcl`).

**6.5 — `checkov` is a required gate.** A suppression is an inline `# checkov:skip=CKV_…:<reason>` inside
the resource block, never a global exclusion; above the block checkov ignores it silently (`SUP-326`).
The state bucket carries three, each structural and explained in `bootstrap/main.tf`: `CKV_AWS_18`
(access logging would be a second bucket holding the same secrets), `CKV_AWS_144` (replication is Stage
12's and would copy state out of Region) and `CKV2_AWS_62` (no notification consumer in the account).

### 7. The first reusable modules

`s3-bucket`, `iam-role` and `kms-key` moved to [Stage 3](stage-03-networking.md) step 1.1a on 2026-08-16:
nothing in Stage 2 consumes a module (2.3; `sso/` and `org-policies/` declare their resources directly),
and an interface written with no caller is a guess ([`docs/plan/history.md`](../history.md) records the
re-scope). The requirements travelled with them: `s3-bucket` enables S3 Bucket Keys and blocks public
access unconditionally; `iam-role` takes a permissions boundary as a required argument, so omitting one
is a decision; `kms-key` has a deletion window, never an immediate delete, and its rotation is off unless
the caller turns it on (Stage 12 decision due 5); every module release is tagged and callers pin the tag
(`conventions.md` §6).

### 8. Teardown/rebuild tooling (D11)

Built 2026-08-16 with no AWS call. [`scripts/tfhygiene/layers.py`](../../../scripts/tfhygiene/layers.py)
is the table and [`scripts/slices.py`](../../../scripts/slices.py) runs `list`, `check`, `up`, `down` and
`status`; the `Makefile` targets call it and own none of the logic.

**8.1 — Each slice declares its layer** (`[P]`/`[D]`/`[E]`) in `layers.py`'s table, the executable form
of `conventions.md` §6's assignment. The order is read from a `RANKS` map keyed by slice name rather than
stored per row, because the dependency runs along the slice axis; a slice name absent from `RANKS`
raises instead of defaulting to the end. `./scripts/slices.py check`, in `make check` and `pre-commit`,
fails a slice on disk with no row, which `make down` would skip in silence (a bill, for an `[E]` slice),
and a row with no slice.

**8.2 — `make up ENV=<env>` / `make down ENV=<env>`.** `down` destroys the `[E]` slices in reverse rank
order and stops the `[D]` instances; `up` starts the `[D]` instances and applies the `[E]` slices. Each
command carries `AWS_PROFILE` from `backend.py`'s `PROFILES` map, never an exported credential (Lesson
25), and `--dry-run` prints every command and runs none.

**8.3 — The refusals; a missing one is a bug.**

1. Never touch a `[P]` slice.
2. `make down` with no `ENV` fails rather than defaulting to everything, in the `Makefile` guard and in
   `slices.py`.
3. `production/pki/` is excluded from every `down` path (D36): rotating a root on a session boundary
   invalidates every client that trusts it.
4. `bootstrap/` is unreachable from either target.

All four were demonstrated 2026-08-16, refusal 3 against a fixture row claiming `production/pki` was
`[E]`, which shows the D36 exclusion is independent of the layer field.

**8.4 — `make status`** reports what runs and the estimated hourly burn, from a static rate table sourced
from `docs/PRICING.md`, never a live pricing call (Lesson 6). It prints why an empty set is empty rather
than `USD 0.00/h`, which a broken read would also print, and a slice it cannot read is `UNREADABLE`,
which makes the total a floor (Lesson 13).

**8.5 — `ENV` names an account folder**, and `sandbox` is business unit 1's allocation rather than *the*
sandbox (D35). The per-unit token is open question 10's, deferred to N=2 together with `ENV_TOKENS` in
`backend.py`.

**8.6 — The Studio-app teardown hook.** `conventions.md` §6 requires `make down` to delete running Studio
apps, discovering the domain id rather than having it pasted in.
[`scripts/down-studio-apps.py`](../../../scripts/down-studio-apps.py) was written before any domain existed,
exiting 1 on finding one rather than 0 forever, so it could not pass quietly once it was needed;
[Stage 6a](stage-06a-unified-studio.md) step 8.2 wrote its body.

### 9. The checks that keep the conventions honest

Written 2026-08-15 as scripts in `scripts/`, called by both `make check` and `pre-commit`, so a gate and a
target cannot disagree; since Stage 8 step 6.2 the CI runs both on every pull request
(`.github/workflows/offline-gates.yml`). Each was demonstrated failing on purpose, and a scanner that
fails to run reports `FAIL`, never a clean section (Lesson 13).

| Check | Script | Where it runs |
|---|---|---|
| 9.1 | [`scripts/check-tf-conventions.py`](../../../scripts/check-tf-conventions.py) | `make check` + `pre-commit` on any `*.tf` |
| 9.2 | [`scripts/check-iam-wildcards.py`](../../../scripts/check-iam-wildcards.py) | `make check` + `pre-commit` on `terraform-live/identity/**` |
| 9.3 | [`scripts/check-ou-coverage.py`](../../../scripts/check-ou-coverage.py) | `make check-ou` only: it needs an SSO session |
| 9.4 | [`scripts/check-index.py`](../../../scripts/check-index.py) | `make check` + `pre-commit` on `policies/` or `POLICIES.md` |
| 3.5 | [`scripts/check-bootstrap-parity.py`](../../../scripts/check-bootstrap-parity.py) | `make check` + `pre-commit` on `terraform-live/*/bootstrap/` |
| 8.1 | [`scripts/slices.py`](../../../scripts/slices.py)` check` | `make check` + `pre-commit` on any `terraform-live/**/*.tf` |

**9.1 — No region literals** (`docs/plan/architecture.md` §4.1): `var.region` in every slice, AZs anchored
on `zone_ids` from tfvars, AMIs from SSM public parameters. The script fails on a hardcoded region in a
`.tf` file (never `backend.hcl`, 2.5), on an AZ selected by index (`names[0]`), and on any
`aws_s3_account_public_access_block` (5.2). It skips full-line comments: a comment creates nothing.

**9.2 — No wildcard account in an ARN condition.** A policy document in `terraform-live/identity/`
carrying `arn:aws:iam::*:role/…` names a role anybody can create in any account. One `Sid` is
whitelisted by name (1c decision 7): `DenyAccountBpaChangeExceptInfrastructure` in
`awsds-org-scp-baseline.json`, which must reach accounts that do not exist yet. The whitelist is checked
in both directions: an entry whose statement no longer carries a wildcard fails. The scan skips nothing,
comments included.

**9.3 — Every OU is accounted for** (5.3). The OU walk is breadth-first over the whole tree. The check
fails when an OU is in neither of `attachments.json`'s lists (the authored map, and the explicit *no
document* list where `Sandboxes` is named with D37), when the map names an OU that no longer exists, when
a mapped document has no file in `policies/`, or when what is attached differs from the map for any of
the four policy types. It binds to the project's own documents by `policies/<name>.json`, and reads no
account-level attachment, since this design has none (`./aws/org-policies.py` §1 is that census).

**9.4 — `check-index.py` joined `make check`.** It decides whether `POLICIES.md` still has a row for every
statement in `policies/`, so a statement added through Terraform without a row fails.

### 10. Documentation

`README.md` gained the repository layout and the AWS resource structure, `docs/REFERENCES.md` the links
used, and the log the decisions below.

---

## The instruments this stage runs on

Written 2026-08-15 to feed AWS-generated identifiers back into commands. What each owns, and what it is
not authoritative about, is in [`aws/INDEX.md`](../../../aws/INDEX.md), "The scripts written for Stage 2".

| Instrument | What it answers |
|---|---|
| [`./aws/org-delegation.py`](../../../aws/org-delegation.py) | Whether the delegation exists and what it reaches: the root (`DEL-6`), nested OUs (`DEL-7`), the operator (`DEL-8`), the policy-type ARNs (`DEL-9`), the `InfrastructureAccess` condition (`DEL-10`). It reads the document and stops before any write (5.0) |
| [`./aws/import-ids.py`](../../../aws/import-ids.py) | Every import id (5.5a (iii)), the placeholder values, and in section 4 what must not be imported |
| [`./aws/tf-backends.py`](../../../aws/tf-backends.py) | The state buckets and their keys side by side, Production's two keys of 3.4 included |
| [`./aws/cloudshell/management-quotas.sh`](../../../aws/cloudshell/management-quotas.sh) | The Organizations account-cap quota, readable in Management only (`SUP-023`) |
| [`./aws/org-policies.py`](../../../aws/org-policies.py) | The id of every attached document, all four policy types |
| [`./aws/cloudshell/management-landing-zone-drift.sh`](../../../aws/cloudshell/management-landing-zone-drift.sh) | The landing zone's drift status and the delegation's presence, read in Management (iii) |

## Validation

Ran 2026-08-16 as `awsds-infra-sandbox-1`, against a throwaway `[E]` slice, `sandbox/scratch-test/`,
holding one SSM parameter. `make down ENV=sandbox` planned `0 to add, 0 to change, 1 to destroy`, naming
the parameter alone, with `bootstrap/` in the refused list and in no plan; `make up` rebuilt it; `make
status` read `UP` before the teardown and `down` after it. The parameter's `Version` restarting at 1
proves the rebuild, since an SSM ARN derives from the name and would be identical either way; the value
was read back from AWS, not from state. A `destroy` empties a state without removing the object, so the
slice's state object was deleted with the folder and its table rows. The run found that Parameter Store
reserves every name beginning with `aws`, so `/awsds/…` is refused (`SUP-067`; the naming rule is in
`conventions.md`).

## Decisions due while executing

Each is recorded in the log.

1. **The exact Organizations delegation document** (5.1): recorded 2026-08-15, its `Sid`s indexed in
   `POLICIES.md`, with the note that it reaches Control Tower's own SCPs.
2. **Whether `production/pki/` shares the Production state bucket** (3.4): it does, under its own key;
   verification (i) found nothing in the bucket forcing one key.
3. **The noncurrent-version lifecycle on the state buckets** (2.1): versions expire at 90 days, with a
   7-day abort for incomplete multipart uploads, set on 2026-08-15 at the first apply because a rule
   added later does not reach what has accumulated. A cost choice, not a compliance one.
4. **How the persona sets' permissions boundary is delivered** (5.2, 1b step 3.4). Settled 2026-08-16:
   inline-only, the boundary object deferred to Stage 3. A customer-managed boundary or policy must exist
   as an `aws_iam_policy` of the same name and path in every account a set is provisioned into, or
   provisioning fails in that account only, and no governed account had a `foundation/` slice; an
   AWS-managed policy exists everywhere but expresses neither deny the design needs. What was deferred is
   the container, not the content: the two denies went into the shared fragment of the six sets at once
   (5.2). No set carries a boundary attachment
   ([`permission-sets.tf`](../../../terraform-live/identity/sso/permission-sets.tf)).
5. **How the placeholders in `policies/*.json` are substituted** (5.5a (i)). Settled 2026-08-16:
   `replace(file(…))` wrapped in `jsonencode(jsondecode(…))`, and `render.py` untouched. Converting the
   placeholders to `${…}` would have edited the generator of the attached bytes in the commit that first
   compares against them, moving the reference and the comparison together. Re-openable when a later need
   for `templatefile()` arises: with the documents imported, the normalising diff is a `plan`.
6. **`import {}` blocks or `terraform import` on the command line.** Settled 2026-08-16: the CLI, with
   the manifest in untracked `aws/output/import-ids.txt`. An `aws_ssoadmin_account_assignment` import id
   carries the target account id and the group GUID, so blocks would put in git the two values the design
   keeps out of it (`aws/INDEX.md` rule 1; `conventions.md`, a group resolved by display name).
   `./aws/import-ids.py` is the regenerable record.

## Risks

- **A plan on `org-policies/` that destroys or re-creates an attachment** is the dangerous outcome, not a
  failed import: a momentary hole in the ceiling of an organization whose only repair path is the
  Management root. A wrong import key plans a create beside an orphan (5.5a (iii)). A plan that is not
  empty is read, never applied to converge.
- **The delegation reaches Control Tower's own guardrail SCPs** (5.1), with no preventive control above
  it (`POLICIES.md`, "The blast radius").

## Verifications to answer while executing

| # | Question and answer | Step |
|---|---|---|
| i | Do the Production bucket's default encryption and TLS-only policy force one key and reject `pki/`'s override? **No, read from the applied bucket 2026-08-15**: the TLS-only statement carries no `s3:x-amz-server-side-encryption-aws-kms-key-id` condition, and SSE-KMS default encryption is a default that a `PutObject` naming another key overrides, so the own-bucket fallback was not needed. **Open:** whether an S3 Bucket Key applies to that override, reported per object as `BucketKeyEnabled`; a `head-object` on the `production/pki/` state object, which exists since Stage 7 applied the slice, answers it. D36's alarm fires either way, scoped to the key (2.7) | 3.4 |
| ii | Does `aws_organizations_policy` accept `type = "DECLARATIVE_POLICY_EC2"` in the pinned provider? **Yes, 2026-08-16**: `awsds-org-declarative-ec2` imported under `hashicorp/aws` 6.60.0 with no `type` diff | 5.2 |
| iii | Does the Organizations policy delegation coexist with the landing zone without raising drift? **Yes, read 2026-08-16 from Management as `AWS Control Tower Admin` / `AWSAdministratorAccess`** through `aws/cloudshell/management-landing-zone-drift.sh`: `driftStatus: IN_SYNC`, version `4.0` equal to the latest, the resource policy present with 5.1a's condition. Two limits: the manifest has no concept of an organization resource policy, so `IN_SYNC` is silence about the delegation, and the landing zone had run once (`CREATE`), so it had not had occasion to disagree; the strong test, `update-landing-zone` or `reset-landing-zone`, is a write and stays refused (Lesson 22). `INV-17` in [`docs/AWS_STATE.md`](../../AWS_STATE.md) carries the reading and its re-reads; `SUP-023` is why a member account cannot take it | 5.1 |
| iv | Does `aws_organizations_organizational_unit_descendant_organizational_units` recurse in the pinned version? **Yes, 2026-08-16**, read with `terraform console` as `awsds-infra-identity`: seven OUs, `Sandboxes` among them at depth 2 under `Interactive`. The slice's postconditions could not prove it, since every name `attachments.json` requires sits at depth 1 | 5.3 |
| v | Is the `for_each` key stable when an OU is added? **Yes, by reading, 2026-08-16**: the keys come from the names `attachments.json` authors, so a new OU adds or changes no key and surfaces in `make check-ou` instead | 5.3 |
| vi | Can the delegated administrator manage a root-attached document, not only an OU-attached one? **Yes, 2026-08-15**: 5.0's readings 3 and 4 | 5.0 |
| vii | Does `CTMULTISERVICEPV1` exempt `organizations:*` for writes? **Yes, by reading the 1d log (2026-08-14)**: the `CT.MULTISERVICE.PV.1` document on `Identity` (`p-fw2pctqw`) carries `organizations:*` whole in its `NotAction`, so writes are exempt with the reads; Organizations answers in `us-east-1` | 5.0 |
| viii | Does `jsonencode(jsondecode(replace(file(…))))` reproduce the attached documents for all four policy types? **Yes, 2026-08-16**: no `content` diff on any of the ten, the RCP and the declarative policy included, while the live bytes stay 1c's console paste, so the comparison is structural. One tracked file changed: `awsds-org-rcp-perimeter.json` wrote one action as `["ecr:*"]` where Organizations holds `"ecr:*"` (`SUP-307`) | 5.5a |
| ix | Does the delegation document accept a `Condition` on `aws:PrincipalArn`, and does the duplicate `AttachPolicy` then answer (a) `AccessDenied` from `awsds-ctadmin-orgfull-identity` and (b) still `DuplicatePolicyAttachmentException` from `awsds-infra-identity`? **Yes to all three, 2026-08-16**: the condition was accepted, (a) answered `AccessDeniedException`, (b) `DuplicatePolicyAttachmentException`, and `DEL-10` turned `pass`. Either leg alone would be indistinguishable from a broken delegation (`SUP-030`) | 5.1a |

---

*Stage index: [stages/INDEX.md](INDEX.md) · Plan core: [GENERAL_PLAN.md](../../GENERAL_PLAN.md)*
