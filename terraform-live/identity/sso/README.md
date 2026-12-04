# `identity/sso/` — the entitlement plane

Permission sets, their policies, and group→account assignments — and nothing that is
person-shaped. Written at [Stage 2 step 5](../../../docs/plan/stages/stage-02-terraform-foundation.md),
against the design of record in [Stage 1b step 3](../../../docs/plan/stages/stage-01b-identity-and-controls.md).

Applied with **`awsds-infra-identity`** — the infrastructure user, on the **Identity** account,
through **`InfrastructureAccess`**. State: the Identity bootstrap bucket, `identity/sso/`.

```bash
./scripts/gen-tfvars.py identity sso && ./scripts/gen-backend-hcl.py identity sso
```

## Why this is a slice of its own

It reaches its objects through the **IAM Identity Center delegated administrator**
(`sso.amazonaws.com`, D10) — a different delegation from the resource-based policy that
[`org-policies/`](../org-policies/README.md) needs, proved by a different stage, failing
independently. The full argument is in Stage 2 step 5; the short form is the last row of its
table: a mistake here costs a person their sign-in, and a mistake there can lock the
organization out of itself.

`sso/` reads nothing from `org-policies/` — there is no `terraform_remote_state` between them.

## What is here, and what is not

| | Here | Not here |
|---|---|---|
| Entitlements | the **six persona sets**, written; **`InfrastructureAccess`**, imported; every group→account assignment | Control Tower's own sets — editing one is landing-zone drift |
| Directory objects | — | the four **users** and five **groups**. They are people: their count grows with headcount, so they stay in the directory and arrive over SCIM in any real deployment (`docs/plan/conventions.md`, "The identity seam") |
| Assignments | the enumerated group ones | the **Account Factory direct assignments** (D32) — re-created by Control Tower, so a property of a vended account rather than something to model; and `Policy Canary`'s, permanently (D29) |
| Boundaries | — | **deferred by decision 4** — see below |

## The rules that shape every file

**Resolve a group by display name, never by GUID.** Group IDs belong to *one* directory
instance; federating to a corporate IdP re-creates every group with new ones. The GUIDs exist
only on the `terraform import` command line (`aws/output/import-ids.txt` §3).

**The grants are enumerated, the floor is discovered, and this slice owns the enumerated
half** (D34). Every assignment is a row somebody typed in [`locals.tf`](locals.tf); a `for_each`
over a *data source* would let an account acquire `DataScientistAccess` by simply existing.
Where a `for_each` does appear here it runs over an **authored map**: `locals.tf`'s own maps for
the sets and assignments, and `backend.py`'s generated tfvars for the cross-account state
read. The name-resolving lookup, `aws_organizations_organization`, turns an authored **name**
into the id the API requires, and the names are exact — Control Tower vended every account with
an ` Account` suffix, and a **suspended** account called plain `Sandbox` is still in the roster.
The cross-account `terraform_remote_state` read (`lake_data`, Stage 5a pass 4c) supplies ARNs no
naming convention may compose.

## What is complete, and what is still owed

The file draws one line: every deny is complete; every allow whose resource is the service or the
account is complete; **no allow is scoped to an object that does not exist yet**. Writing those from the
naming convention would be guessing at an interface, and in an S3 ARN an `awsds-*` wildcard
means any bucket of that shape *on earth*. An allow scoped to an object arrives with the stage that
builds the object:

| Stage | Set | What |
|---|---|---|
| Stage 5a, 2026-08-19 | `DataScientistAccess` | **the drop-box write's identity half**, every ARN read from the consumer and lake slices' state (Stage 5a pass 4c). **No lake-read grant will ever arrive**: vended access hands the engine credentials through `lakeformation:GetDataAccess`, already held, and a direct `s3:GetObject` on a registered prefix is the bypass D13 exists to exclude. The Athena workgroups and the derived zone's prefixes left on 2026-08-26 (D19 revised), so the set carries no `athena:` action |
| 2026-08-23, the user's decision | `DataScientistAccess` | the **S3 Access Grants vending handshake**, `s3:GetDataAccess` + `s3:ListCallerAccessGrants`, so a laptop vends prefix-scoped **project-role** credentials for its SMUS project storage (consumer: `s3-read-write/`). It is the customer-managed policy `awsds-org-project-storage-vending`, created by each member's `foundation/` (`persona-vending.tf`, which carries the argument) and referenced here by name, because the inline document had no room for it (the size discipline below). **The handshake opens no object**: a per-project Access Grants grant does, and it is revocable without touching either half. **Apply order: the members before this slice** |
| Stage 7 step 5.6, 2026-10-22 | `DataScientistAccess`, `DataScientistProdAccess`, `DevEnvStewardAccess` | the ECR repository ARNs, so pull and metadata reads are not account-wide: the `dev-env` pull for the first set, the application repositories' metadata and pull for the second, `dev-env` and `base` metadata for the third |
| Stage 8 step 3.9, 2026-10-22: no grant | `DeploymentManagerAccess` | a promotion's evidence is read in GitLab, and an S3 read would decrypt nothing behind the set's `DenyDecryptOutsideTheWorkflowService` |
| Stage 9 step 5.1, 2026-10-22, provisioned in Production | `DataScientistAccess`, `DataScientistProdAccess` | the production set gains the enforced `awsds-prod-athena` workgroup (`EnforceWorkGroupConfiguration` is what makes the output location not the user's choice), the named output prefixes and their listing, the results-zone read/write under `results/`, the data CMK through S3, the `awsds-prod-debug` assumption (its step 6) and `lakeformation:GetDataAccess` with the LF-Tag reads, without which step 2.3's regrants reach nothing; every ARN read from `production/data/` and `production/sagemaker/`'s states (`deployment_target`, generated), the prefixes from `backend.py`'s `PERSONA_READ_PREFIXES`, the list `production/data/`'s bucket policy reads too. The two warehouse denies are the shared fragment `redshift_denies`, which both data-science sets compose. `DataScientistStagingAccess` gains **nothing** — Stage 9 step 5.2 only reads it back (no Athena, `DenyEveryWrite` intact) |
| Stage 10 decision 11, 2026-10-22, provisioned in Sandbox, Staging and Production | `DeploymentManagerAccess` | the six `airflow-serverless:` reads of a workflow run (`ReadWorkflowRunStatus`) and `kms:Decrypt` only when the request's encryption context carries `aws:airflow-serverless:workflow-arn` (`DecryptWhatTheWorkflowServiceEncrypts`), D31's decrypt deny moved to `DenyDecryptOutsideTheWorkflowService` for every other request. No S3 object's context carries that key, so the set decrypts no output. The data key's policy is the other half (Stage 9's `data/` slices). `kms:ViaService` `airflow-serverless.<region>.amazonaws.com` narrows the allow to the workflow service's calls (decision 11's option A, 2026-10-26) |
| Owed: Stage 6 | `DataScientistAccess` | Studio use against the blueprint-provisioned domain. **No `iam:PassRole` is owed**: a job runs as the project role under the D13 boundary, and no set in this slice grants a SageMaker create or start, so no persona passes a role |
| Deferred by decision 4 | all six | **the permissions boundary** — see below |

## The boundary, deferred by decision 4

Decision 4 (2026-08-16) defers it. A customer-managed boundary must exist as an `aws_iam_policy`
of the same name and path **in every account a set is provisioned into**; a reference that does
not resolve fails *provisioning*, per account, in an account nobody is watching. So no
`aws_ssoadmin_permissions_boundary_attachment` is written here.

**What defers it is the decision itself** — which sets get one, what it denies, and who applies the
member half first. The mechanism exists: the vending policy above is an `aws_iam_policy` in each
member's `foundation/`, referenced from here by name.

**The content did not wait.** The two denies step 5.2 wanted from every boundary —
`iam:CreateRole` and `iam:UpdateAssumeRolePolicy` — are in
[`policies-shared.tf`](policies-shared.tf), because the carve-outs they defend
(`DenyAccountBpaChangeExceptInfrastructure`, `DenyCatalogMaintenanceRunsExceptMaintenanceRole`)
are attached, and a carve-out cannot defend itself.

## The size discipline

Three of these sets are long enumerated denies, and a permission set **becomes an IAM role** in
every account it reaches — where the inline-policy limit is far lower than the Identity Center
API's. So `terraform plan` fails on an oversized policy (`var.inline_policy_max_bytes`) and
`terraform output inline_policy_bytes` reports the margin. If it fires, the answer is a
customer-managed policy, not a larger threshold — which lands back on decision 4.

**It fired on 2026-08-23**, on `DataScientistAccess`, at **10217 of 10240** — 23 characters
against a statement costing ~251 — and the vending handshake became the customer-managed
`awsds-org-project-storage-vending` in each member's `foundation/`.

## Pointers

| Question | File |
|---|---|
| What each set is *for*, persona by persona | [Stage 1b step 3](../../../docs/plan/stages/stage-01b-identity-and-controls.md) — the design of record |
| Why six are written and one is imported | 1b step 3.9 |
| The import commands and their ids | [`infrastructure-access.tf`](infrastructure-access.tf), and untracked `aws/output/import-ids.txt` |
| Naming, tags, the identity seam, the IAM rules | [`docs/plan/conventions.md`](../../../docs/plan/conventions.md) |
| What is deployed right now | [`aws/INDEX.md`](../../../aws/INDEX.md) — `list-identities.py` §3 |

---

*Slice index: [`terraform-live/README.md`](../../README.md) · Plan core: [GENERAL_PLAN.md](../../../docs/GENERAL_PLAN.md)*
