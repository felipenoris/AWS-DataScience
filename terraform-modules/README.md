# `terraform-modules/` — the reusable half

The roster: `vpc`, `vpc-egress`, `s3-bucket`, `kms-key`, `iam-role`, `wireguard`, `consumer-data`,
Stage 6's `ecr-repo`, `sagemaker-prereqs` and `sagemaker-denies`, Stage 8's `deploy-role` and Stage 10's
`orchestration`.

`sagemaker-denies` **creates no resource**: it holds one `aws_iam_policy_document` and outputs its JSON.
What earns it a tag is that the same statements have to reach several objects, in different accounts,
written by different services — the persona permission sets in `terraform-live/identity/sso/`, the D13
permissions boundary that `sagemaker-prereqs` imposes on the roles the SMUS blueprint authors, and the
Workloads OU SCP in `terraform-live/identity/org-policies/`. Sharing the *values* while duplicating the
*structure* is how one intent enforced in two places diverges (Lesson 33), so both live here: the persona
sets and the boundary compose the result through `source_policy_documents`, and `identity/org-policies/`
compares its SCP's copy with it on every plan. The cost: `identity/sso/`, the entitlement plane, carries a
module dependency.

## A module is written once a caller exists

Writing a module before a caller exists is guessing at an interface, which
[`docs/plan/conventions.md`](../docs/plan/conventions.md) refuses to do for a second Sandbox unit's
slices. `bootstrap/` consumes none by rule (step 2.3).

## Modules are consumed by git tag, never by branch

```hcl
module "state_bucket" {
  source = "git::git@github.com:felipenoris/AWS-DataScience.git//terraform-modules/s3-bucket?ref=s3-bucket-vX.Y.Z"
}
```

A module that moves under a caller breaks that caller at `apply` time, in whichever account happened to run
next, never in the commit that caused it. A tag is the only reference that cannot move.

This is also why `bootstrap/` will never consume one (step 2.3): a tag has to exist before it can be
referenced, and bootstrap is the slice that makes every other slice possible, so a dependency on the tree
it bootstraps is a cycle nobody can unwind.

## A module consuming another module

`consumer-data` calls `kms-key` the way a slice does: by git tag, from origin. Nothing about the rule above
changes; the **order** gains a link, and skipping one fails loudly.

```
commit 1  kms-key edited            ->  tag kms-key-vX.Y.Z        ->  push
commit 2  consumer-data (calls it)  ->  tag consumer-data-vX.Y.Z  ->  push
commit 3  the slices (call that)
```

One rung can be a **relative path** rather than a tag: `sagemaker-prereqs` calls `kms-key`, `iam-role`
and `s3-bucket` by tag, and calls `sagemaker-denies` by `../sagemaker-denies`. Terraform's git getter
clones the whole repository and resolves a submodule inside that clone, so the pin on the shared
document is `sagemaker-prereqs`'s own tag, and a change to the denies is a new tag at this level too.
`identity/sso/` and `identity/org-policies/` call `sagemaker-denies` by tag, like any other caller.

Stage 8's `deploy-role` nests the same way: it calls `iam-role` by `../iam-role`, so its own tag pins the
role's shape. It holds one deploy role's design, its trust, its ceiling, its state access and its misuse
rule, which the accounts the deploy runner reaches must not spell differently, because
`./aws/cicd.py` reads them as one contract.

Stage 10's `orchestration` calls `iam-role` by tag, as `sagemaker-prereqs` does. It holds the chain layer
above a deployment project's workflows and the workflows' failure rules, which Staging and Production must
not spell differently: the Staging leg tests what Production runs (D20), and `./aws/orchestration.py`
reads both accounts as one contract. The CI/CD CLI creates the workflows themselves.

Skip a rung and `terraform init` stops at `invalid ref: "<tag>"` — the message
[Recipe B](../docs/plan/runbooks/terraform-changes.md) step 5 is written to prevent, one level deeper.
Recipe B is unchanged; it runs **once per rung**, bottom-up.

This does not license a module whose only job is to bundle other modules. `consumer-data` earns its nesting
because it holds a design — a key policy, the settings-before-links ordering, the re-grant pair — that the
consumer accounts must not spell differently. A module that only forwards variables adds a tag to maintain
and answers no question.

## What goes here, and what does not

**Here:** what more than one slice instantiates, or a design several accounts must not spell differently.
**`consumer-data` is a whole slice's design rather than one resource shape**: its callers differ only in
which account they name, and a second business unit's Sandbox (D35) would be one more.

**Not here:** anything applied against a specific account. That is a *slice*, and it lives in
[`terraform-live/`](../terraform-live/README.md). A module has no state, no backend and no account; a slice
has all three.

---

*Layout: [`docs/plan/conventions.md`](../docs/plan/conventions.md) §6 · Deployed tree:
[`terraform-live/README.md`](../terraform-live/README.md)*
