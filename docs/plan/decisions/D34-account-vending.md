# D34 — Account vending is a standing capability, not a bootstrap job

**Status:** Decided (2026-08-09): `AWS Control Tower Admin` is kept enabled as the standing owner of Control Tower administration — OUs and accounts, from the console, never from Terraform. D33's retirement is withdrawn.

**Amended 2026-12-04 (user):** Stage 14, the automated vending of a Sandbox per business unit, is removed from the plan, so every account, a second unit included, is vended on rung 1 below. The post-vend baseline gains account-level S3 Block Public Access (item 3), which that stage owed every vended account, and the vendor's readings of 2026-10-20 are cited from [`docs/REFERENCES.md`](../../REFERENCES.md) alone.

**In one line:** The account list is not static, so the ability to create accounts and OUs gets a permanent owner instead of an end date — and the Organization staying outside Terraform is exactly why console vending cannot make any state inconsistent.

**Related decisions:** [D16](D16-break-glass.md), [D23](D23-ou-structure.md), [D29](D29-policy-canary.md), [D32](D32-account-factory-sso-user.md), [D33](D33-control-tower-admin-user.md), [D35](D35-sandbox-cardinality.md)

**Referenced by stages:** [Stage 1a](../stages/stage-01a-landing-zone.md), [Stage 1b](../stages/stage-01b-identity-and-controls.md), [Stage 1c](../stages/stage-01c-preventive-policies.md), [Stage 1d](../stages/stage-01d-org-wide-enablement.md), [Stage 2](../stages/stage-02-terraform-foundation.md)

**Refined by [D35](D35-sandbox-cardinality.md):** this decision says the account list is not static; D35 says *which part* of it is not — everything structural keeps the console flow below, while `Sandbox` alone multiplies per business unit. The automated flow D35 gave it was removed from the plan on 2026-12-04, so a second unit takes the console flow too.

---

## Rationale and consequences

**The premise changed, not the mechanism.** D33 sized this user as "a bootstrap credential with a defined
end" on the strength of one sentence — vending "is a finite job that ends inside Stage 1a" — and
`docs/plan/institutional-delta.md` rejected AFT on the same premise, "created once". The premise is false. A
sandbox for a different line of work, a second data domain, a per-workload staging account are ordinary
requests, and each is an account. **D33 anticipated this in its own revision trigger** — *"any stage
after 1a needs Account Factory, at which point the owner question above must be answered rather than
deferred"* — so this decision is that trigger firing, not a reversal of its reasoning. It is Lesson 7
applied to a *frequency* premise instead of a price: a rejection that rests on "this happens once" goes stale
in the direction that flatters the rejection.

**The decision.** `AWS Control Tower Admin` stays enabled and is the named owner of Control Tower
administration: creating OUs, vending accounts through Account Factory, enrolling accounts, and landing-zone
updates. Console only, no Terraform. It is recorded in `secrets/emails.md` (by the user, 2026-08-09) and in
`docs/ORGANIZATION.md`.

**Why this identity and not the narrow path D33 preferred.** The job splits into two classes and only one of
them fits `AWSAccountFactory`:

- **vending an account into an OU that already exists** → `AWSServiceCatalogEndUserAccess` on Management, from
  the **Service Catalog** console. Narrow, and enough.
- **creating an OU, enrolling an existing account, updating the landing zone** → the **Control Tower console**,
  which AWS documents as reachable only by members of `AWSControlTowerAdmins`.

Creating OUs is part of the stated job, so the narrow path does not cover it, and splitting the job across
two identities to avoid a permission that one of them holds anyway buys nothing. What the choice buys is
that **the infrastructure user gains no *standing* Management-account reach**, so D32's shape — one
administrator, one MFA device, over the vended accounts — survives intact. Read *standing* literally: that
user is administrator of `Identity`, and an Identity Center delegated administrator can edit the membership
of `AWSControlTowerAdmins`, so what is absent is the assignment and not the path to it. Stage 1b step 8's
alarm covers the difference.

**What this costs, as a permanent condition rather than a window.** D33 sized the exposure as "MFA plus a
short window" and the window is now open-ended, so the control set is restated with the mechanism named
(Lesson 5):

- **MFA on this user is the standing control**, not a stopgap for a few days.
- **Stage 1d step 9's Object Lock must be in *compliance* mode.** This principal is administrator *of Log
  Archive*, so it holds `s3:BypassGovernanceRetention` and governance mode is transparent to it. Compliance
  mode is now the only thing that keeps the audit trail surviving its own administrator, indefinitely.
- **Stage 1b step 8's alarm on Control Tower group membership stays and gains a second reason:** with this
  user standing, the cheapest way to acquire its reach is to be added to its group.
- **The inbox collision is permanent.** The login address is the Management root's, so the break-glass SNS
  subscription (Stage 1a step 5) must be a different address, and since every address here is a `+alias` on
  one mailbox, the **SMS endpoint** is the only part of that separation that is real.
- **Do not repoint it at a non-root address.** D33's argument is untouched by this decision and is stronger
  under it: Control Tower owns the object, a landing-zone update may re-create it under the root address, and
  the renamed one would be left behind as a dormant administrator.
- **Separation of duties: none.** The identity that creates accounts also administers the account holding the
  audit trail, and nobody approves a vend. One human, one lab; recorded in
  `docs/plan/institutional-delta.md` rather than argued away.

## Terraform state, and what replaces drift

**Console vending cannot make any Terraform state inconsistent, structurally.** No state in this project
manages the Organization: principle 1 keeps the Management account out of Terraform entirely, so
`aws_organizations_account` and `aws_organizations_organizational_unit` are declared nowhere, and a state file
only tracks what a configuration declares. There is nothing to drift, before or after Terraform starts
holding state elsewhere.

**The failure mode that replaces drift is silent.** Drift is code and reality disagreeing, and
`terraform plan` reports it. This is reality holding something the code never mentioned, and `terraform plan`
reports **"No changes"**. A console-vended account is *invisible*, not *drifted*, and three of the things
Stage 2 moves into `terraform-live/identity/` are where that matters:

- **SCP/RCP attachments**, which attach to **OUs**. An OU created from the console carries no policy set until
  code attaches one.
- **Permission set assignments.** A vended account arrives holding only the direct Account Factory assignment
  (D32) and nothing from the group model.
- **Enumerated ARN and account-ID conditions**, which `docs/plan/conventions.md` requires to be lists rather than
  wildcards. A new account is silently outside every one of them — Lesson 14, arriving through a new door.

**The rule is a mechanism: the floor is discovered, the grants are enumerated** (mechanism corrected
2026-08-15, after 1c's execution, as `docs/plan/conventions.md`'s D34 bullet also carries). In
`terraform-live/identity/org-policies/`, everything that must cover *everything* — the root SCP/RCP set, the
tag policy, the declarative policy — is **attached to the organization root and inherited**, so an OU or
account created yesterday from the console is covered the moment it exists, with no `for_each` to run:
coverage is bought by the attachment point. **The per-OU attachments cannot be discovered** — the four OU
documents differ and three OUs carry none by decision (D37), so a `for_each` over discovered OUs would
attach something to `Sandboxes` and silently reverse D37. The OU→document map is **authored**, and the
`aws_organizations_*` data-source walk feeds **Stage 2 step 9.3's check** instead: an OU in no map is a red
`make check`, not a silent attachment. Permission set assignments stay **explicit**, because a new account
silently acquiring `DataScientistAccess` is the failure this design exists to prevent, and they live in the
sibling slice, `terraform-live/identity/sso/`, because the two halves are reached through two different
delegations (Stage 2 step 5). *To verify while writing Stage 2:* that the data sources enumerate OUs at the
nesting depth this organization uses — **answered on 2026-08-09 and the answer is 2** (D23: `Sandboxes` under
`Interactive`), so a single-level enumeration over the root's children misses every Sandbox account — and
that the `for_each` key is stable enough that adding an OU does not re-create the existing attachments.

## The flow for an added account

1. **The gate is the axis and the OU, and it comes before the account exists.** A new account declares which
   axis it is on — lifecycle, ownership, or platform — and which OU's policy set it needs. If an existing set
   fits, and "another sandbox" almost always means the `Interactive` set, the account joins that OU and
   inherits SCP, RCP, tag policy and the region control for free. If no set fits, **the request is an OU
   decision, not an account decision** (D23: an OU earns its existence when two or more accounts need the same
   policy set), and it goes through the `Policy Canary` battery (D29) before it is attached anywhere real.
2. **The owner is `AWS Control Tower Admin`**, per the decision above.
3. **The post-vend baseline is code that already exists**, which is why account N+1 is cheap:
   `terraform-live/<env>/bootstrap/` for the state bucket, the identity slice for the assignments, OU
   membership for the policy set, `foundation/` if the account needs a VPC, an `awsds-infra-<env>` SSO profile,
   and the mandatory tags. **Account-level S3 Block Public Access is set by hand, from inside the account**:
   the setting has no cross-account API, and the root SCP denies `s3:PutAccountPublicAccessBlock` to every
   principal but the `InfrastructureAccess` Identity Center role (Stage 1c decision 7), so the new account's
   own `awsds-infra-<env>` profile sets it, `./aws/account-bpa.py` reads it, and the vend's log records it.
   **For an interactive account, name what it pulls in** — Stage 3 (VPC, private
   hosted zone associations), Stage 4 (peering and VPN reach), Stage 6 (domain association and a project
   profile). That list makes the real cost of "just one more sandbox" visible at the moment somebody asks
   for it, which is the point of the gate.
4. **Quota headroom is a standing item, not a stage pre-flight.** Keep slack for a failed provisioning that has
   to be retried; a closed account holds its slot until it is permanently closed, 90 days after the close,
   and spends its e-mail address: the address it holds at closure can never become another account's
   primary address, so one meant for a later vend is changed before the close, with `account
   start-primary-email-update` (read 2026-10-20: [`docs/REFERENCES.md`](../../REFERENCES.md)'s Account
   Factory and account-closure readings); addresses follow the `+alias` convention already in
   `secrets/emails.md`.

With no retirement there is no "vend the account before disabling the only identity that can vend", so
**deferring an account is a scheduling choice with no structural cost**, which makes postponing `Staging`
until the quota increase is granted an ordinary decision rather than an ordering hazard.

**The ladder has three rungs, not two, and naming only the outer ones is how the status quo wins by
forfeit.** A revision trigger offering a choice between "keep doing it by hand" and "adopt a whole product"
resolves itself: on the day it fires, AFT looks expensive — probably correctly — and the conclusion becomes
"so we carry on manually", with the middle option never considered.

| Rung | What it is | What it costs |
|---|---|---|
| 1. **Today** | Account Factory from the console, by the owner above | nothing; the request has no diff and no review |
| 2. **The middle** | `aws_servicecatalog_provisioned_product` against the **Account Factory product**, with `AccountEmail`, `AccountName`, `ManagedOrganizationalUnit` and the SSO fields as provisioning parameters | one slice; a principal **in Management** whose rights reach past Service Catalog to `organizations:CreateAccount` and Identity Center's directory, which reopens the ownership question above; and `prevent_destroy`, because terminating that resource **unenrolls the account** and moves it to the root without closing it, so a destroy leaves a running account outside every OU policy set (read 2026-10-20: [`docs/REFERENCES.md`](../../REFERENCES.md)'s Account Factory and account-closure readings) |
| 3. **AFT** | the full product: its own management account, pipelines, per-account customization repositories | a dedicated account slot plus metered services |

> **A rung the ladder never had, whose premise is now measured false** (2026-09-06, Stage 6b step 0.5b).
> Every rung above creates the account **through Account Factory**, because an account created any other
> way was not enrolled — which is why `aws_organizations_account` appears under "declared nowhere" and not
> as an option. **The landing zone has `remediationTypes: INHERITANCE_DRIFT` set, i.e. account
> auto-enrollment ON**, so an account created with `organizations:CreateAccount` and placed in a
> **registered OU** receives that OU's baseline and controls on its own, eventually consistent within
> minutes to hours. A rung between 1 and 2 therefore exists: **one `aws_organizations_account` resource and
> no Service Catalog**. It still needs a principal in Management, because `CreateAccount` and `MoveAccount`
> are callable from the management account alone: the ownership question rung 2 reopens stays, narrowed to
> Organizations rights with no Service Catalog and no Identity Center directory writes (read 2026-10-20:
> [`docs/REFERENCES.md`](../../REFERENCES.md)'s Account Factory and account-closure readings).
> **What it costs, and the reason this is a note rather than a re-decision:** no provisioned product is ever
> created, so the console's *Update account* flow has nothing to update, enrolling and unenrolling become
> moves into and out of a registered OU, and Stage 6b step 3.5's "read the parameters back" has no analogue.
> **Nothing is re-decided here**: this decision's revision trigger is frequency, not mechanism. Stage 14,
> removed from the plan on 2026-12-04, recommended this rung over rung 2, its principal in Management
> holding no Service Catalog rights and no directory writes on `*`; which rung is this decision's
> revision, and the user's. It is written down so the next reading of this
> ladder starts from the measurement instead of from the premise (Lesson 7).

Rung 2 keeps the account being created **by Account Factory**, so Control Tower enrolment, guardrails and
baseline are untouched; it only moves who fills in the form. *To verify before writing it:* the product name
and the exact parameter keys, which change between landing-zone versions. [`docs/REFERENCES.md`](../../REFERENCES.md)
holds the vendor's reading of both (2026-10-20); the binding one, the product's own parameters read in
Management, is the user's. **No stage uses rung 2**: every account, a second Sandbox unit included, is
vended on rung 1.

**Revision trigger:** account creation becoming frequent enough that the post-vend baseline is run from memory
rather than read, or a second human joining — at which point the **ladder above** is walked from rung 1, not
jumped to rung 3, with the cost of whichever rung is chosen *measured* into `docs/PRICING.md` first (Lesson 6),
including whether AFT requires a dedicated management account, which would itself consume an account slot.
What is **no longer** a trigger: Control Tower re-creating or re-enabling this user, which D33 tracked
because the plan promised a retirement. It promises one no longer.

---

*Index: [decisions/INDEX.md](INDEX.md) · Plan core: [GENERAL_PLAN.md](../../GENERAL_PLAN.md)*
