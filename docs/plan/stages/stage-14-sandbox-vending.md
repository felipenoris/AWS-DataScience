# Stage 14 — Per-business-unit Sandbox vending

| | |
|---|---|
| **Status** | **Removed from the plan on 2026-12-04**, at the user's request, and the number 14 is retired. Nothing the stage planned was built. Its pre-vend half ran: `./aws/vending.py` (`VN-1`..`VN-6`) read the hand-built unit on 2026-10-18 as nine passes and one note, and was deleted with the stage. The [log](../../log/log-stage-14-sandbox-vending.md) keeps that run, the vendor's readings of 2026-10-20 and the removal |

[D35](../decisions/D35-sandbox-cardinality.md) keeps `Sandbox` one account per business unit, and N is 1. No
stage vends a second unit: one would be vended like any account, on [D34](../decisions/D34-account-vending.md)'s
console flow and post-vend baseline. Isolation between business units inside the one Sandbox is SMUS projects
plus [Stage 16](stage-16-sandbox-lake.md)'s per-group prefixes.

## Where the stage's content lives

| Content | Home |
|---|---|
| The vendor's Account Factory and account-closure readings of 2026-10-20, behind steps 2 and 6 | [`docs/REFERENCES.md`](../../REFERENCES.md), "The Account Factory and account-closure readings"; D34's ladder and its item 4 summarise them |
| Account-level S3 Block Public Access on a new account, step 3b | D34's post-vend baseline, item 3 |
| What a unit costs | [`docs/PRICING.md`](../../PRICING.md) §3, *A Sandbox unit*: 3.50 USD/month at rest |
| Where the VPN terminates, the stage's central question | [D38](../decisions/D38-single-egress-hub.md): the designated hub, `VPC-Networking` in Production |
| What a domain unit scopes, Stage 6f step 9.1 | [Stage 6f's log](../../log/log-stage-06f-data-governance.md), 2026-09-18 |
| The plan as it stood | `git show 2c036514:docs/plan/stages/stage-14-sandbox-vending.md` |
