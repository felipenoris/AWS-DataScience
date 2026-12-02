# D26 — The development experience: SageMaker Unified Studio, and where its domain lives

**Status:** Decided (2026-08-08): one SageMaker unified domain — a DataZone V2 domain — in the Data Governance account (renamed from Data Management in the same decision), with account associations to Sandbox and Development; the two classic per-account Studio domains are dropped.

**Amended 2026-09-05:** the associated set is **N Sandboxes**, not N + 1 — the `engineering` project profile and the second member's eleven blueprint configurations are unwound at [6b](../stages/stage-06b-development-becomes-staging.md). A deployment target is still never associated: the SageMaker Unified Studio CI/CD CLI deploys only into existing SMUS **projects**, so using it as the promotion path would require a domain association, the Tooling blueprint and a `datazone:*` carve-out in `Workloads`. It is used at most as an **exporter** on the Sandbox side; the pipeline stays the deployer (D28).

**Amended 2026-10-15 ([D41](D41-sagemaker-application.md)):** the CI/CD CLI is the deployer between the
Sandbox projects: it puts an application from its repository into the `dev` project and the `test`
project and makes the bundle the pipeline promotes, measured in the lab on 2026-10-15. A deployment
target is still never associated, and the pipeline stays the deployer in Staging and Production (D28).

**Amended 2026-10-17 ([Stage 18](../stages/stage-18-staging-deployment-project.md)):** `Staging Account`
is associated for the length of one measurement, a project whose only member is the identity that
deploys, and the association is removed at that stage's pass 8. Production is not associated, and the
sentence above holds unless the stage's verdict reopens D41 item 2.

**Amended 2026-10-26 ([Stage 6f](../stages/stage-06f-data-governance.md) decision 1, the user's, for a
pilot):** the domain's own account provisions one project, `governed-lake`, from the profile
`lake-publishing`: a `Tooling` environment with spaces off that publishes the lake's tables to the
catalog, so the business catalog and the technical catalog meet in the account that approves. The
registry still runs no user compute; [D22](D22-data-governance-account.md)'s amendment lists what the
account gains. A deployment target is still never associated. **Reverted 2026-12-02** (Stage 6f step
11.12): `governed-lake` and the `lake-publishing` profile are deleted, and the domain's own account
provisions no project.

**Amended 2026-10-31 ([Stage 19](../stages/stage-19-smus-native-data-product.md) decision 6 (b), the
user's):** Staging and Production are associated as a standing state, each holding one deployment
project from the `deployment` profile, `Tooling` with spaces off and `DataLake` on demand, whose
members are the identities that deploy and the approver Stage 19 decision 15 names; the CI/CD CLI
deploys every stage, and Production publishes its own data product. The association is made at Stage
19 4.2 and `DenyDataZoneEntirely` revised at its 4.1; until then the one-line summary below holds. The
domain is still a registry: a deployment project runs no space and no SageMaker AI domain (Stage 18
question i). "Staging and Production are never associated" in the rationale is the record of
2026-08-08; [D41](D41-sagemaker-application.md)'s "Where production runs" carries the reopening.

**Amended 2026-11-11 ([Stage 19](../stages/stage-19-smus-native-data-product.md) decision 19 (c), the
user's):** the `test` stage is retired. The CI/CD CLI deploys to the `dev` project and, from Stage 19
step 4.9, to a deployment project in Staging and in Production; the pipeline's `bundle` job makes the
bundle from `dev` with nothing deployed in Sandbox.

**Amended 2026-11-11 (Stage 19 step 4.2):** Staging and Production are associated to the domain, the
standing state decision 6 (b) of that stage took on 2026-10-31. The act is `ram:AssociateResourceShare`
on the domain's share, the call the console makes (`SUP-349`). Each account will hold one deployment
project, with no space and no SageMaker AI domain, so the domain stays a registry.

**Applied 2026-09-06.** The `engineering` profile is destroyed, the second member's **22** objects (11 blueprint configurations and their 11 grants) are gone, and the association was removed from the member side — `studio.py` reads one associated account and one project profile. `US-4` fails if the retired name ever returns.

**In one line:** One SageMaker unified domain (DataZone V2) in Data Governance, associated to the Sandboxes and, since 2026-11-11, to Staging and Production for a deployment project each; a registry, never a runtime.

**Related decisions:** [D12](D12-budget-ceiling.md), [D17](D17-interactive-vs-runtime.md), [D20](D20-staging-account.md), [D21](D21-development-account.md), [D27](D27-catalog-maintenance.md), [D28](D28-workflow-contract.md), [D41](D41-sagemaker-application.md)

**Referenced by stages:** [Stage 1a](../stages/stage-01a-landing-zone.md), [Stage 4](../stages/stage-04-vpn.md), [Stage 5a](../stages/stage-05a-data-foundation.md), [Stage 6](../stages/stage-06a-unified-studio.md), [Stage 7](../stages/stage-07-gitlab-runners-ecr.md), [Stage 8](../stages/stage-08-cicd-pipelines.md), [Stage 10](../stages/stage-10-orchestration-promotion.md), [Stage 18](../stages/stage-18-staging-deployment-project.md)

---

## Rationale and consequences

Reverses the Stage 6 note that recorded Unified Studio as deliberately not used. Two of that note's three reasons expired: **official Terraform support arrived in 2026-07** — the `aws-ia/terraform-aws-sagemaker-unified-studio` module provisions the domain and its IAM through the `aws` provider (≥ 6.51) and project profiles, blueprints and projects through **`awscc`** (Cloud Control, ≥ 1.89) — and SageMaker Catalog supplies the publish/subscribe governance layer `docs/plan/institutional-delta.md` said only an institution would have. What survives of the old argument is the *order of construction*: the Glue + LF-Tags substrate is still built first and by hand (Stage 5a), so the portal is a storey, not the foundation. **Where the domain lives, and why it is not Development.** A first draft put it in Development, which was wrong the way this plan has been wrong before (the `staging` Glue namespace inside Production, D20): it placed a resource from the **ownership** axis inside an account on the **lifecycle** axis. AWS's own multi-account guidance is governance-first — the *Governance account* hosts the domain, its users, account associations, project profiles, projects, Git connections and SageMaker Catalog. This project already has that account; what it lacked was the name. So `Data Management` becomes **`Data Governance`** and takes the domain, which also buys a mechanical gain: DataZone fulfils an approved subscription by **writing a Lake Formation grant**, so co-locating the business catalog with the technical catalog makes every approval local rather than cross-account. **The domain is a registry, not a runtime**, which is what keeps D17 and D21 intact. It holds projects, profiles, blueprints, memberships and the catalog; it holds no notebook, app, job or project bucket. Blueprints provision into the *associated* accounts, chosen by the project profile: an **`experimentation`** profile provisioning into **Sandbox** (the unit of work is a notebook), an **`engineering`** profile provisioning into **Development** (the unit of work is a pipeline). The Sandbox/Development boundary is strengthened rather than weakened: it stops depending on which URL a person opens and becomes a property of the project. The D21 graduation is unchanged, the move of code between the two projects' git repositories. **Staging and Production are never associated** — deployment targets stay headless, and D28 defines what crosses instead. **That sentence got a policy line behind it on 2026-08-08** (Stage 1c step 7): the `Workloads` OU denies `datazone:*` in full, and the organization root denies `datazone:CreateDomain` everywhere except the `Data` OU, so "one domain, in Data Governance, and deployment targets stay headless" is preventive rather than conventional. The correction matters for its shape: the old control named three `sagemaker:` actions, right for the classic Studio this decision replaced, and nobody re-read it when the interactive surface changed underneath it. That creates a coupling — INT-12's fallback (a domain per Interactive account) is now forbidden by the root deny until that policy is amended. **Blueprints enabled and no others:** Tooling; **Lakehouse Catalog in its Glue/Athena form, not the Redshift Serverless variant**, whose per-query RPU minimum has no place under D12; and **ML experience**, whose per-project SageMaker AI domain is where the Stage 6 VPC-only and IAM-condition hardening applies. **Consequences in the Data OU.** Its policy set becomes "no *user* compute" rather than "no compute at all": `datazone:*` is carved out as a control plane, in the sense Lake Formation always was, alongside D27's genuine-compute carve-out for crawlers. The account still has no VPC, so a CodeConnections host cannot reach the private GitLab from here — INT-13 falls to its manual-push fallback, accepted rather than paid for with a VPC and a peering. **Authentication** is Identity Center — **the domain must be created in IdC's home Region; verify before creating, since neither can move**. **Cost:** DataZone metadata is request- and storage-priced (`docs/PRICING.md`), cents at lab scale; the cost lever is which blueprints exist, not the domain. **Revision trigger:** if the domain/portal model fights the lab (IdC region coupling, blueprint rigidity, a portal outage blocking all work), the classic two-domain Stage 6 design is in git history and rebuilds from the same substrate.

**Revised 2026-08-19 (Stage 6 decisions 4-5).** The blueprint sentence above named two objects that do not exist as written: the Glue/Athena surface is `LakeHouseDatabase` (API name `DataLake`), while `LakehouseCatalog` is Redshift-Managed-Storage-backed and is **not** enabled; and there is no "ML experience" blueprint — the per-project SageMaker AI domain comes from **`Tooling`**, which is where the Stage 6 VPC-only and IAM-condition hardening applies. The enabled set and its three categories are [`docs/SMUS.md`](../../SMUS.md)'s table. What this decision keeps is the principle — a registry, never a runtime — and the `RedshiftServerless` exclusion under D12.

---

*Index: [decisions/INDEX.md](INDEX.md) · Plan core: [GENERAL_PLAN.md](../../GENERAL_PLAN.md)*
