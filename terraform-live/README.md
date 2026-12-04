# `terraform-live/` — the deployed tree

One folder per controlled AWS account, each sliced into independently applied units. This is the tree
that describes what actually exists in an account; the reusable code it calls lives in
`terraform-modules/` and is consumed **by git tag, never by branch** — a module that moves under a caller
is a broken caller.

> **The authoritative layout is [`docs/plan/conventions.md`](../docs/plan/conventions.md) §6, and it is not
> repeated here.** That file carries the full annotated tree with every slice and its `[P]`/`[D]`/`[E]`
> layer: two copies of a directory tree drift, and the copy that drifts is always the one somebody reads
> first. **This README explains how the tree is organised.** When the two disagree, conventions §6 wins.

> **What the network slices build — the addresses, the routes, both egress paths, the security groups — is
> [`docs/NETWORK.md`](../docs/NETWORK.md), also not repeated here.** This file says how the tree is
> organised; that one says what is on the wire, and `./scripts/check-network-doc.py` fails when a slice
> creating a network object is not named in it.

## What is here today

`make slices` prints the live table: every slice with its layer and a line of contents, read from
[`scripts/tfhygiene/layers.py`](../scripts/tfhygiene/layers.py), whose comments carry each row's
reasoning. A slice's `.tf` comments, and its README where it has one, say why each resource has its shape.

**Every slice folder must declare its D11 layer** in `layers.py` — `[P]` persistent, `[D]` dormant, `[E]`
ephemeral. A slice created without a row fails `make check`, because `make down` silently skips what it
has never heard of — for an ephemeral slice, a bill nobody is told about. The `egress/` slices are `[E]`,
priced by their interface endpoints at the measured `docs/PRICING.md` §3 rate, so `make up ENV=…` /
`make down ENV=…` act for real and `make status` reports a burn; the end-of-session reading is
`./aws/egress.py` §6.

**A slice folder is created by the stage that first writes a `.tf` file into it.** Conventions §6 lists
slices before they exist, and git tracks no empty directory, so a skeleton of empty slices would be a
second copy of §6's listing that drifts silently.

### The bootstrap slices

**Every account folder has a `bootstrap/` slice, one slice copied per account**: the same `main.tf`,
`variables.tf`, `outputs.tf`, `providers.tf`, `versions.tf` and `.terraform.lock.hcl` — **the state
bucket and the KMS key that encrypts it, and nothing else**. Two files may differ, and each is a file of
its own so the rule can be blunt: `backend.tf`, commented out until a slice has migrated, and
`production/bootstrap/pki-key.tf`, D36's second state key (Stage 2 step 3.4).
**`./scripts/check-bootstrap-parity.py` enforces the rest** — byte-identical, `backend.tf` compared with
the comment markers stripped, and any other unshared file a failure. Bootstrap is the slice every other
slice depends on, so it consumes no module (Stage 2 step 2.3).

**`bootstrap/` is the only slice whose `backend.tf` starts commented out**: it creates the bucket that will
hold its own state, so it applies once with local state and then migrates (Stage 2 step 2.2). Every other
slice declares its backend from the first `init` and never holds local state at all.

### Files shared or generated across slices

**Some slices keep files copied from a sibling, and `./scripts/check-copies.py` fails on a divergence**;
its `COPIES` table names every pair. `staging/foundation/` and `production/foundation/` share the deploy
role's grants, `apply-application.tf` and `deploy-project.tf` (Stage 8 step 4.1, Stage 19 step 4.8), and
what one account adds sits in its deploy role's own file. The two `studio/` slices are one slice but for
`project-roles.tf` and `fence.tf`, which name each account's own project role and the buckets and
repositories that role never touches, and the file one account adds: Production's `warehouse.tf` (the
warehouse load's session as the project's role) and Staging's `staging-test.tf` (the deploy role's
`DESCRIBE` on each product database and its tables). A module would turn each change of a grant that
changes at its first applies into a tag.

**Two files per slice are generated and untracked**, because a `.tf` file may hold neither of the values
they carry — the backend cannot interpolate anything, and the region may not be a literal
(`check-tf-conventions.py` scans for it). Both are written from `scripts/tfhygiene/backend.py`, one table
with two writers, so the region the backend records and the region the provider uses cannot disagree:

```bash
./scripts/gen-tfvars.py      sandbox bootstrap   # terraform.auto.tfvars: region, env, environment_tag
./scripts/gen-backend-hcl.py sandbox bootstrap   # backend.hcl: bucket, key, region, kms alias
```

**`versions.tf` carries the same constraints in every slice**, because Terraform has no repository-wide
pin: the constraint belongs to each root module. The copies are not byte-identical:
`check-bootstrap-parity.py` compares only the `bootstrap/` slices. What is enforced is the property that
matters, by [`scripts/check-provider-locks.py`](../scripts/check-provider-locks.py): the
`required_version` and the `hashicorp/aws` constraint must equal `sandbox/foundation`'s, **a second
provider block is explicitly permitted**, and every committed `.terraform.lock.hcl` must carry Stage 2
step 6.3's three platforms. The second provider is `awscc`, declared in each slice's own `versions.tf`
(`grep -l awscc terraform-live/*/*/versions.tf` lists them), because some resources exist in no other
provider at all: the V2 project profile, the blueprint configuration's
`environment_role_permission_boundary` — which is how the D13 boundary reaches roles **DataZone authors**
(INT-15) — and the DataZone policy grant (`awscc_datazone_policy_grant`, both layers of the create
authorization).

### The network and the hub

**`foundation/` is `[P]`** in each account with a network: the VPC, its subnets, the gateway endpoints,
the private hosted zones, the peerings and zone associations. **`egress/` is `[E]`**: the interface
endpoints and the DNS Firewall. **`probes/` is `[E]` as well and is an instrument rather than
infrastructure**: the hosts the perimeter and the peerings were measured from, kept on disk because a
probe that has to be rewritten is a probe nobody re-runs. **`data-governance/` has no `foundation/` and
never will** (D22 — a registry needs no VPC), which is why `layers.py` carries an explicit comment where
its row would be.

**`[D]` is not a slower `[E]`.** The `[D]` rows are the two hub hosts in `VPC-Networking`,
[`production/vpn/`](production/vpn/) (rank 40) and [`production/proxy/`](production/proxy/) (rank 41), and
GitLab's [`production/tooling/`](production/tooling/) (rank 52). **`make hub-up` / `make hub-down` start
and stop the two hub hosts together** and destroy nothing; a spoke's `make up ENV=…` **refuses** while
the proxy is stopped, naming it, because under D38 a stopped proxy is the estate's whole internet gone. A
stopped tunnel is reported beside it and never refuses: since D39 nothing a spoke applies, and no session
it opens, needs the private network. Creating or changing a `[D]` host is
always a deliberate `terraform apply`: an SSM-resolved AMI re-plans as a *replacement*, and a routine
bring-up is no place to rebuild the only way in. `make status` reads a `[D]` row's **power state from
EC2**, not its state file, or a stopped host would report a burn forever.

**GitLab's session is `make gitlab-up` / `make gitlab-down`** — `--only tooling,egress,runners`, in rank
order: VPC-SharedServices' endpoints applied, the host started, the runners applied, and the hub left
alone; `gitlab-down` walks the same order backwards. `tooling/` ranks above `egress/`'s 50 because the
host's Session Manager agent registers through the `ssm` endpoint, so the host starts after the endpoints
exist and stops before they are destroyed. It holds the `t4g.large`, its 20 GiB data volume and the two
internal records, and its proxy bypass list is a dated literal, since a `[D]` slice cannot read a
destroyed `egress/`'s output. `make up`/`make down ENV=production` **never touch the hub pair** (refusal 6
in `scripts/slices.py`): a Production session that stopped the proxy would blackhole every peer's spoke.
The host's Name tag is `awsds-prod-gitlab`, not the slice's name, and `layers.DORMANT_HOST_NAMES` is where
the dormant hook learns it.

**`runners/` is raised by `make gitlab-up`**, with GitLab and `egress/` (`RUNNERS=0` leaves it out), and
destroyed by `make gitlab-down`; `make up ENV=production` applies it too, with the account's other `[E]`
slices. The build runner exists only while an apply sets `build_runner`, which `make gitlab-up BUILD=1`
alone does; every other apply of the slice creates or keeps the deploy and test runners and destroys a
build runner. Each runner's first boot waits for GitLab and registers from its token container
([`docs/plan/runbooks/gitlab.md`](../docs/plan/runbooks/gitlab.md) §K); the slice reads `egress/`'s
generated `no_proxy`, which is the dependency its rank records.

**The `[D]` slices are where the layer decides the folder rather than the topic.** The hub's durable
things — the WireGuard Elastic IP, two security groups, the **host private key's Secrets Manager
container** and the proxy's allow-list parameter — are `[P]` and live in
[`production/networking/hub-anchors.tf`](production/networking/), one slice away from the two `[D]`
instances that consume them; the proxy wears its instance's own address (6g decision 1). Each is named
from outside the slice (every client `.conf` pins the WireGuard address as its `Endpoint`; Stage 7's
GitLab rule names the group; every instance the `[D]` slices ever boot reads the key), and **a reference
is only worth writing if what it names outlives the thing using it**: a WireGuard address that changed
would strand every client config until each was edited. No policy names either address (D39, Stage 6g).
The **value** in that secret is never Terraform's — it is put there by the user at enrollment and read by
the host at first boot ([`docs/plan/runbooks/vpn.md`](../docs/plan/runbooks/vpn.md) Part K owns every
event that touches it). GitLab's anchors sit in `production/foundation/` by the same rule. The Elastic IP
was transferred from Sandbox at 6c step 4.5, and `sandbox/foundation/vpn-anchors.tf` is one `removed {}`
block with `destroy = false`, forgetting the address there without releasing it.

### The lake

**`data-governance/data/` is the lake, all `[P]`**: the account data CMK, the lake buckets, the Glue
catalog, Lake Formation's settings, registrations, LF-Tags and grants, and `shares.tf`, the cross-account
grants that are how a consumer reaches the lake at all. [Its README](data-governance/data/README.md)
indexes every control. **The consumer side is one module applied per account**:
`terraform-modules/consumer-data/`, called by `sandbox/data/`, `staging/data/` and `production/data/`, so
the design lives once and each slice says only which account. Each holds the account's own
`DataLakeSettings`, its `alias/awsds-<env>-data` CMK, the resource links to the lake, and the local
re-grants without which a held share cannot be used by anybody.

**Two properties of the lake slice are unlike anything else in the tree, and both are permanent:**

- **it cannot be destroyed.** The `Data` OU SCP denies `s3:DeleteBucket` with no principal carve-out, so a
  `terraform destroy` here stops at the first bucket. Every name in it is permanent, and the amendment
  procedure is the stage file's, not a `-target` away;
- **it applies in two steps, and the plan does not say so.** `aws_lakeformation_data_lake_settings` owns
  values Terraform cannot state an intention about — the two `Create*DefaultPermissions` blocks, which act
  at *creation* time — so the settings land alone under `-target`, are read back, and only then does the
  rest of the slice create a database. That is **Recipe D** in
  [`docs/plan/runbooks/terraform-changes.md`](../docs/plan/runbooks/terraform-changes.md), and it is the
  procedure for every account that gains this resource.

### SageMaker Unified Studio and the warehouses

**SageMaker Unified Studio is split by which account may hold what** (D26).
`data-governance/governance/` is the registry and nothing else: the DataZone V2 domain, its roles, the
project profiles and their `CREATE_PROJECT_FROM_PROJECT_PROFILE` grants. **No compute lives there and
none ever may**: `sagemaker:Create*` is denied in that account by the `Data` OU document, a deny that stays
free because no blueprint is enabled there, and Stage 6 step 0.4 reads the slice's own plan for any
`aws_sagemaker_*` resource before every apply. The runtime's prerequisites are
`terraform-modules/sagemaker-prereqs/` applied in the member accounts, `sandbox/sagemaker/` and each
deployment target's `studio/`: the blueprint provisioning and manage-access roles, the project CMK and
bucket, the D13 boundary the blueprint imposes on every project role it authors, and the blueprint
grants. **They declare no project environment and never will** — DataZone owns those, and a Terraform
resource for one would fight the blueprint.

**The SMUS slices apply twice, and the second apply is a different sitting rather than a continuation.**
The SMUS account association is an act outside Terraform, the console's or `ram associate-resource-share`
on the domain's share (`SUP-349`), so the blueprint configurations (in a Sandbox's `sagemaker/`, and in a
deployment target's `studio/`) and the project profiles (in `governance/`) cannot exist until the account
association exists (it auto-accepts — org-scoped RAM share, no invitation is ever issued; measured
2026-08-21). Both halves ride on `SMUS_ASSOCIATED` in `scripts/tfhygiene/backend.py`, a list whose rows
are **measurements, not intentions**.

**`warehouse/` (rank 53, `[P]`) and `warehouse-compute/` (rank 54, `[E]`) split one store across two
layers**, in Sandbox and Production ([D40](../docs/plan/decisions/D40-redshift-warehouse.md),
[Stage 5b](../docs/plan/stages/stage-05b-redshift-serverless.md),
[Stage 9](../docs/plan/stages/stage-09-deployment-targets.md) 9.1). Redshift Serverless has
`create-workgroup` and `delete-workgroup` and nothing in between — no pause, no stop, no zero-capacity
setting — so *powered off* means *does not exist*, which is `[E]`. The namespace stays `[P]` because it
holds the schemas, the database users, the roles and every `GRANT`, none of which Terraform wrote and none
of which a plan can see (conventions §5.1 rule 2). `make up ENV=sandbox` raises the compute only with
`GROUPS=redshift` (`slices.py` refusal 11), and `make down ENV=sandbox` removes it and **not** the
Redshift Managed Storage, which is the irreducible price of keeping the data. The slice's own README is
[`sandbox/warehouse/README.md`](sandbox/warehouse/README.md).

### The identity plane

**[`identity/sso/`](identity/sso/README.md) is the entitlement plane**: the **six persona permission
sets**, their inline policies, and every **group→account assignment**; the seventh set,
`InfrastructureAccess`, is **imported**, because it is the credential the apply runs as. Users and groups
are not here and never will be — the identity seam. Two rules shape it: a group is resolved by **display
name**, and the assignments are **enumerated** while the policy floor is discovered (D34). It reads data
sources it does not own: `aws_organizations_organization`, for the single purpose of turning an authored
account **name** into the id an assignment requires — the same shape `attachments.json` uses from the
other side — and one cross-account `terraform_remote_state` data source, the lake's `data/`, for the
drop-box and lake-CMK ARNs the persona statements name exactly instead of wildcarding. **So
`identity/sso/` applies after that slice, despite ranking above it**: `scripts/tfhygiene/layers.py`'s
`RANKS` comment owns the inversion and says why the rank is not moved.

[`identity/org-policies/`](identity/org-policies/README.md) holds the organization's **preventive policy
documents** — the JSON attached to the organization root and to the OUs in
[Stage 1c step 7](../docs/plan/stages/stage-01c-preventive-policies.md), plus `render.py`, which substitutes
this organization's identifiers into the templates and writes the pasteable copies to untracked
`aws/output/`. Those documents were pasted into the Management console by hand, which is why they live in
a file at all: an import compares a document against itself instead of against a re-typing. **That folder
is a slice as well as a document store**: every policy and attachment in it is imported and none created,
the `for_each` keys derived from the same `attachments.json` that the OU coverage check (Stage 2 step 9.3)
reads.

### Checks and the change procedure

**Checks stand over this tree.** The surfaces are `pre-commit`, the repository's `Makefile` and the CI,
[`.github/workflows/offline-gates.yml`](../.github/workflows/offline-gates.yml) (Stage 8 step 6.2), which
runs the other two on every pull request; all three call the same scripts:

```bash
make check      # offline: every gate a commit must pass; the Makefile's `check` recipe lists them
make check-ou   # OU coverage: needs an SSO session as the infrastructure user on Identity
```

Three of the checks exist because nothing else can enforce their rule: **no `.tf` in this tree may declare
`aws_s3_account_public_access_block`** (the SCP that denies the API carves out exactly the principal every
slice applies as, so the apply would *succeed*); **no policy document in `identity/` may carry a
wildcard-account ARN** except the one statement whitelisted by `Sid`; and **no tracked `*.tfvars` may carry
a private key**, which `./scripts/check-tfvars-shape.py` enforces by **structure** because content is
unenforceable here: the WireGuard peers roster is the one deliberately tracked tfvars, and a WireGuard
private key is 44 characters of bare base64 that no scanner can tell from the public halves that roster
commits on purpose (`pre-commit`'s `detect-private-key` reads PEM armor). So the gate allowlists which
tfvars may be tracked and which top-level keys each may assign, and fails a `host-key.auto.tfvars` by name:
the host key lives in a `[P]` Secrets Manager secret.

**Set `TF_PLUGIN_CACHE_DIR` before working in this tree**, or every slice downloads its own ~250 MB copy of
the AWS provider — `terraform validate` in the pre-commit hook runs `init` per slice:

```bash
export TF_PLUGIN_CACHE_DIR="$HOME/.terraform.d/plugin-cache"
```

**The by-hand change procedure is [`docs/plan/runbooks/terraform-changes.md`](../docs/plan/runbooks/terraform-changes.md)** —
the recipes, the two-commit tag order a module change requires, and the table of what to do when a hook
blocks the commit. The CI runs the offline gates and never plans or applies, so for `plan` and `apply`
that runbook *is* the pipeline.

## What decides where something goes

1. **Which account?** → the top-level folder. The account is the only hard boundary AWS offers
   ([`README.md`](../README.md), "Account segregation"), so it is the first cut.
2. **Which slice?** → the sub-folder. `layers.slice_dirs_on_disk` also reads an application's slice one
   folder further down, `<account>/app/<app>/` (Stage 8 decision 12), a shape no account holds: an
   application deploys through the CI/CD CLI (Stage 19 item 31). A slice is one Terraform state and one
   `apply`. The seam between two
   slices is a *reason*, not a size: `identity/` is split into `sso/` and `org-policies/` because the two
   reach their objects through **different delegations**; `production/pki/` is split from `foundation/`
   because foundation is opened to change a CIDR and that edit would otherwise decrypt the root CA; and
   the hub's anchors sit in `production/networking/` rather than in `production/vpn/` or `production/proxy/`
   because they are `[P]` and the hosts are `[D]`. **Question 3 answered differently for two halves of one
   topic is a slice boundary** — the general form of all three.
3. **Which layer?** → `[P]` persistent, `[D]` dormant (stopped, not destroyed), `[E]` ephemeral (destroyed
   between sessions). This is principle 7 — *pay nothing while idle* (D11) — and it is a property of the
   slice, so `make down` can act on whole slices rather than on hand-picked resources.

## The account folders

Names only — no account id ever enters a tracked file. The profile column answers "who runs
`terraform apply` here".

| Folder | Account | OU | Profile that applies it |
|---|---|---|---|
| `identity/` | Identity | `Identity` | `awsds-infra-identity` |
| `sandbox/` | Sandbox Account 1 | `Sandboxes` | `awsds-infra-sandbox-1` — **one such folder per business unit** (D35), N is 1 today |
| `data-governance/` | Data Governance | `Data` | `awsds-infra-data` |
| `staging/` | Staging Account | `Workloads` | `awsds-infra-staging` |
| `production/` | Production | `Workloads` | `awsds-infra-prod` — **the only account with more than one VPC**, which is why `VPC_CIDRS` and `VPC_NAME_SUFFIXES` are keyed by **(account, slice)** rather than by account |

**No folder for Management, Log Archive, Audit or Policy Canary, and each absence is a rule.** Management is
bootstrap-only and never Terraform (principle 1); Log Archive and Audit are Control Tower's, and editing
their contents is landing-zone drift; `Policy Canary` is deliberately empty (D29) — the day something is
created there, the account has stopped being what it is for.

## What does not live in this tree

- **`terraform-modules/`** — the reusable code. `terraform-live/` composes; it does not define. The roster,
  and what each module is for, are [`terraform-modules/README.md`](../terraform-modules/README.md)'s — re-typing
  the count here is how the two drift. Every caller in this tree pins one **by git tag**, and the two-commit
  order that requires is the runbook's.
- **People.** Identity Center **users, groups and memberships** stay in the directory; only **entitlements**
  — permission sets, boundaries, group→account assignments — are Terraform, in `identity/sso/`. The seam and
  its reasoning are in `docs/plan/conventions.md`, "The identity seam".
- **OUs and accounts.** They are created from the console (D34), outside every state. Nothing here declares
  them, so they cannot drift — but a new OU can end up with no policy attached and a new account outside
  every enumerated condition, with `terraform plan` reporting *"No changes"* either way. Hence the rule that
  survives it: **the floor is discovered and the grants are enumerated** — where "discovered", because every
  must-cover-everything document sits on the **organization root**, means *inherited* coverage plus a
  `make check-ou` that fails on an OU nobody accounted for, **not** a `for_each` that attaches. See
  [`docs/plan/conventions.md`](../docs/plan/conventions.md), the D34 bullet, for why the distinction is load-bearing.
- **`aws_s3_account_public_access_block`** — never declared in any slice. The account-level setting is made
  by hand in Stage 1c step 7.4 and then denied by the SCP of step 7.5; it reads exactly like something that
  belongs in `foundation/`, which is why the exclusion is written down in three places.
- **The Region restriction.** It is a Control Tower **managed control** (`CT.MULTISERVICE.PV.1`, decision 6),
  not a hand-written document — so it is not in `identity/org-policies/` and not in any slice.

## Pointers

| Question | File |
|---|---|
| The full slice-by-slice tree, with the `[P]`/`[D]`/`[E]` layer of each | [`docs/plan/conventions.md`](../docs/plan/conventions.md) §6 — **the authority** |
| Naming, tags, the IAM rules, the identity seam | [`docs/plan/conventions.md`](../docs/plan/conventions.md) |
| What the policy documents are and what each may not become | [`identity/org-policies/README.md`](identity/org-policies/README.md) |
| **What every policy statement does, and why it exists** — all four types | [`identity/org-policies/POLICIES.md`](identity/org-policies/POLICIES.md) |
| **What governs the lake** — bucket-policy branches, the key policy, tag assignments, LF grants | [`data-governance/data/README.md`](data-governance/data/README.md) — the same one-row-each discipline, for the lake's own controls |
| **What governs the lake's consumer side** — the per-account CMK policy, the account's `DataLakeSettings`, the re-grants | [`terraform-modules/consumer-data/README.md`](../terraform-modules/consumer-data/README.md) — one README for the module the consumer `data/` slices call, because the design lives once and is applied per account; the persona's identity-side half is `identity/sso/`'s |
| Which stage builds a given slice | [`docs/plan/stages/INDEX.md`](../docs/plan/stages/INDEX.md) |
| What is deployed right now | [`aws/INDEX.md`](../aws/INDEX.md) and [`docs/AWS_STATE.md`](../docs/AWS_STATE.md) |

---

*Plan core: [GENERAL_PLAN.md](../docs/GENERAL_PLAN.md) · Rules: [`docs/plan/conventions.md`](../docs/plan/conventions.md)*
