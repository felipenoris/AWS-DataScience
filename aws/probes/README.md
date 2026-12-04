# `probes/` — the SCP battery as a program

The reasoning is [`docs/plan/runbooks/scp-battery.md`](../../docs/plan/runbooks/scp-battery.md); this
folder is the same battery as a program. The runbook says why each probe is shaped the way it is and what
each outcome means; the script runs them, classifies the answers and reports. Read the runbook once; run
the script every time.

```bash
./aws/probes/scp-battery.py              # read-back, then every phase
./aws/probes/scp-battery.py --phase ou   # one phase — see the table below
./aws/probes/scp-battery.py --list       # what would run, and in which account
```

`-h` or `--help` prints the usage, the script's docstring, and runs nothing; an argument the script does
not take prints the reason and the usage on stderr and exits 2, before any session is checked.

| Phase | Measures | Notes |
|---|---|---|
| `root` | the two documents on the organization root (7.5) | five `creates` probes, canary only |
| `ou` | the four per-OU documents (7.6) | nothing here can create anything, in any account; a Bedrock row bills at most one output token |
| `region` | `CT.MULTISERVICE.PV.1` (7.7) | the pair — `us-east-1` denied *and* `us-west-2` still working |
| `rcp` | `awsds-org-rcp-perimeter` (7.8) | all floor, no deny — the finding, not an omission |
| `tags` | `awsds-org-scp-tag-enforcement` (7.8) | the triple; the single-tag row is the whole test |
| `decl` | `awsds-org-declarative-ec2` (7.8) | four `creates` probes with **no** `--dry-run`, canary only |

`awsds-org-tag-policy` has no phase: it carries no `enforced_for`, refuses no call, and so offers nothing
to attempt. It is read, not probed.

| File | What it is |
|---|---|
| `scp-battery.py` | The driver: sessions, real-id resolution, classification, report, exit code. Runs on the repository's uv project like every other script (`#!/usr/bin/env -S uv run --quiet`) |
| `probes.py` | The battery itself, as data: a list of `probe(...)` calls, no AWS in it. Amending the ceiling means editing this file and nothing else |
| `readback.py` | Compares the policies of every type *attached in the organization* against the documents in `terraform-live/identity/org-policies/policies/`, before any probe runs |

## The battery is not read-only

`CLAUDE.md` says every script under `aws/*` performs only read-only operations, which is what makes those
scripts safe to run without asking. This folder is the exception, written into that rule: a preventive
control can only be measured by attempting the thing it prevents, so the battery calls write actions on
purpose. It reaches authorization and leaves `AccessDenied` events in CloudTrail.

Nothing is created, and that is a declared field rather than a promise — see the safety classes below.
The neighbours in `aws/` are run to gather information; this one is run deliberately, when a policy has
just been attached or amended.

## The script measures, the human attaches

`scp-battery.py` never creates, updates, attaches or detaches a policy. A document changes by an apply of
[`identity/org-policies/`](../../terraform-live/identity/org-policies/README.md), and a candidate is
attached to `Policy Test` by hand, as `AWS Control Tower Admin` on Management or as `awsds-infra-identity`
through `DelegatePolicyLifecycleToIdentity` (the runbook, "The identities the battery runs as"); the script
only measures what the attached ceiling does. A tool that
could both change the ceiling and report on it could report on a ceiling it had just changed, and the
preventive layer rests on the report being independent of the change.

## The outcomes of a run

```
ok   ou   data   deny   DENY-SCP   p-gl01bcdm   data: ec2:CreateFleet (7.6a)
ok   ou   identity allow ALLOWED   reached-authorization   identity: glue:StartCrawler is ALLOWED here
FAIL region canary deny ALLOWED    dry-run      region: ec2 in us-east-1 must be denied
```

| Outcome | Means |
|---|---|
| `DENY-SCP` | An explicit deny in a **service control policy**; the detail column is the policy id the API named — attribution without CloudTrail. AWS names one policy even when several deny, so a document that appears in no row is attached but unexercised (Lesson 20). A refusal whose wording names no policy but carries an authorization id is read through the evaluation AWS recorded for it (IAM's Access Troubleshooter, a preview), and the detail is the policy id and the statement's Sid: STS's `AssumeRole` refusals name no policy |
| `DENY-RCP` | The same, in a **resource control policy**. Different wording, same attribution |
| `DENY-DECL` | A **declarative policy**, enforced in the service's control plane, so it names no policy id. The attribution is the exception message, and the detail column says which one arrived: `custom-message` is ours, `AWS-default-msg` means the `exception_message` did not survive the upload |
| `DENY-NOT-SCP` | `AccessDenied` naming **no** policy — an IAM or permission-set deny. It answers a different question from the one being asked and is never counted as the ceiling working. When the refusal carried an authorization id, the detail is the explicit deny's policy type and Sid, or why the evaluation was not read (`authz: not recorded` after half a minute of asking, `authz: <error>`); an evaluation that is an implicit deny leaves it empty |
| `ALLOWED` | `DryRunOperation`, an exit code of 0, or the wording that proves *this action* reached authorization — declared per probe, because "the service validates first" is a property of the action, not of the service (Lesson 21) |
| `UNTESTED` | The call never reached authorization. Not a pass and not a failure: a probe that needs a better input, usually a real id |

`FAIL` marks a row whose outcome contradicts its expectation, in either direction: a `deny` that came back
`ALLOWED` is a hole in the ceiling; an `allow` that came back denied is the ceiling reaching something it
should not. Either exits 1. A dead SSO session exits 2 and records nothing: it makes every probe read
exactly like a deny.

A third kind of `FAIL` is not a probe result: `NO-CREDENTIALS`. Credentials that will not vend are not
always an expired token — on 2026-08-14 the RCP denied the Identity Center sign-in itself, in every
member account at once (`SUP-012`). The two cases share an exit code and differ only in the wording, so
the driver reads it: an expiry still exits 2; anything else is recorded once per account as a floor breach, and the
probes behind it are marked `UNTESTED` rather than dropped, so the totals stay honest and *which* accounts
failed becomes the diagnosis (Lesson 24).

The report lands in `aws/output/scp-battery-<stamp>.txt`, untracked, with account ids masked.

## Amending the battery

Add the probe next to its statement's siblings in `probes.py`:

```python
probe(<phase>, <account>, <expect>, <allowed-regex or None>, <safety>, <label>,
      [<aws args...>])
```

- **`expect`** — `deny` (the ceiling must stop it) or `allow` (a cross-check, or the must-still-succeed
  floor). The floor is the half that composition can only make stricter, so a failure there is real no
  matter which document caused it.
- **`allowed-regex`** — the wording that proves this action reached authorization
  (`EntityNotFoundException`, `ValidationException`, …). Omit it with `-` and anything that is not a deny
  is reported `UNTESTED` rather than assumed allowed. Getting this field wrong is the one way to make the
  script lie, and it lies in the flattering direction.
- **`safety`** — `creates` for a creation-shaped probe with no `--dry-run`. The driver refuses to run
  those outside `Policy Canary`; give it a `--dry-run` form or leave it on the canary. `--dry-run` is not
  always the safer choice: a declarative policy is enforced in the service's control plane, so a dry-run
  form returns `DryRunOperation` whether or not the policy is attached — it would report a hole in the
  ceiling on every run.
- **`@AMI@`, `@SUBNET@`, `@ACCT@`** are substituted with real ids read from the account being probed. Use
  them wherever an invented id would be rejected before authorization.

Then run the script. A new statement that produces no `DENY-SCP` row naming its policy is attached and
unexercised — the state this battery exists to make visible.

---

*Runbook: [`docs/plan/runbooks/scp-battery.md`](../../docs/plan/runbooks/scp-battery.md) ·
Documents: [`terraform-live/identity/org-policies/`](../../terraform-live/identity/org-policies/README.md) ·
Statements: [`POLICIES.md`](../../terraform-live/identity/org-policies/POLICIES.md)*
