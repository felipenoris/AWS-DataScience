# AWS CLI

**Before typing a listing by hand, check [`aws/INDEX.md`](INDEX.md).** The read-only scripts there
capture the Organization tree, the accounts and the whole Identity Center directory into `aws/output/`,
from a named local profile rather than from CloudShell. This file holds the one-off recipes and what the
scripts do not cover.

## Signing in

The SSO token is keyed by the `sso-session` name, not by profile or account, so one login covers every
profile that names that session. This configuration has one session per person, as a rule:

| `sso-session` | Who signs in | Profiles it covers |
|---|---|---|
| `awsds` | the **infrastructure user** | every `awsds-infra-*`, plus `awsds-policy-canary` |
| `awsds-ctadmin` | **`AWS Control Tower Admin`** | `awsds-ctadmin-orgfull-*` — `AWSOrganizationsFullAccess` in a member account, the only CLI this user has |
| `awsds-scientist` | **Data Scientist User** | `awsds-scientist-sandbox` (`DataScientistAccess`), `awsds-scientist-staging` (`DataScientistStagingAccess`) and `awsds-scientist-prod` (`DataScientistProdAccess`) — three permission sets, one person, one session |
| `awsds-deploy` | **Deployment Manager User** | `awsds-deploy-*` — `DeploymentManagerAccess` |
| `awsds-governance` | **Governance Manager User** | `awsds-governance-*` — `GovernanceManagerAccess` |
| `awsds-devenv` | **Dev Env Steward User** | `awsds-devenv-*` — `DevEnvStewardAccess` |

```bash
aws sso login --sso-session awsds
```

The question is which identity to pick in the browser, and where the work is about to land — never
which profile to log in with. A profile whose session is not logged in fails in a way that reads like a
permission problem. `aws sts get-caller-identity` before the first real call tells the two apart, and the
assumed-role ARN it prints is the evidence of which permission set answered (`docs/GLOSSARY.md`,
"Permission set").

That check reads the CLI's cache, never the token Terraform reads. Past the SSO token's `expiresAt` the
CLI answers from cached role credentials, which live four hours from their vend (`SUP-012`), while
Terraform refreshes the token itself and fails (`SUP-465`). Before a plan or an apply, read the
infrastructure session's token; a time ahead of the clock is the one Terraform signs in with:

```bash
jq -r .expiresAt ~/.aws/sso/cache/$(printf %s awsds | shasum | cut -c1-40).json
```

The naming: the session names the **person**; the profile is `awsds-<person>-<account>`, and the segment
between names the **role** wherever one person holds several (`-infra-`, `-ctadmin-orgfull-`). The persona
rows drop that segment because person and role coincide. The exception: `awsds-scientist-sandbox`,
`awsds-scientist-staging` and `awsds-scientist-prod` carry different permission sets, told apart by the
account and not by the name.

### One session per person

The cache is keyed by the session name, so a shared session is a single token, and the profile you switch
to is not the identity you switch to. Point two profiles of two users at one session, log in as the first,
then use the second: the CLI calls `sso:GetRoleCredentials` with the first user's token asking for the
second user's role. The portal refuses, because that user has no such assignment — at credential vending
time, which is neither an IAM `AccessDenied` nor a missing grant (Stage 4 step 8.3's control-plane pair).
Lesson 25 is the general form.

`aws sso logout` clears the cache for every session, not only the one named, so switching persona by
persona costs the infrastructure user's token too. That is a re-login, never a lockout: every
permission set signs in and calls AWS from any network (D39; `SUP-015`).

**The login's browser step is a sign-in of that browser.** Answered in the browser that holds the
SageMaker portal as another user, it ends the portal session, and the next portal act lands on the
sign-in page (`SUP-016`). `./aws/login.py` therefore passes `--no-browser`: the CLI prints the URL and the
code, and the URL goes to another browser or a private window.

## Account names and ids

Run as the **infrastructure user** on **Identity**, where Organizations reads answer;
`./aws/list-identities.py` section 2.4 holds the same listing.

```
aws organizations list-accounts --profile awsds-infra-identity --query 'Accounts[].[Name,Id]' --output table
```

A variable inside an ARN is braced under zsh: `arn:aws:iam::${ACCOUNT}:role/NAME`. Unbraced,
`$ACCOUNT:r` is zsh's root modifier, which drops the `:r`: the ARN reads `…ole/NAME`, and a CloudTrail
lookup by it answered no event (2026-10-21).

## Identity Store id

Run as the **infrastructure user** on **Identity**, the Identity Center delegated administrator (D10).

```
aws sso-admin list-instances --profile awsds-infra-identity
```

## The statements attached to each OU

Run as the **infrastructure user** on **Identity**, profile `awsds-infra-identity`: every Organizations
policy read answers from there; only `controltower list-enabled-controls` needs Management.

Read the `Sid` list, never the policy id or its name (Lesson 23): Control Tower packs per enablement, so
which of an OU's documents holds a given control differs between OUs. The walk is depth-aware because
`Sandboxes` is nested.

```bash
P=awsds-infra-identity; ROOT=$(aws organizations list-roots --profile $P --query 'Roots[0].Id' --output text); walk() { for ou in $(aws organizations list-organizational-units-for-parent --parent-id "$1" --profile $P --query 'OrganizationalUnits[].Id' --output text); do echo "=== $(aws organizations describe-organizational-unit --organizational-unit-id $ou --profile $P --query 'OrganizationalUnit.Name' --output text) ($ou)"; for pid in $(aws organizations list-policies-for-target --target-id $ou --filter SERVICE_CONTROL_POLICY --profile $P --query 'Policies[].Id' --output text); do [ "$pid" = "p-FullAWSAccess" ] && continue; echo "  $(aws organizations describe-policy --policy-id $pid --profile $P --query 'Policy.PolicySummary.Name' --output text) ($pid)"; aws organizations describe-policy --policy-id $pid --profile $P --query 'Policy.Content' --output text | python3 -c 'import json,sys; print("    "+", ".join(s.get("Sid","?") for s in json.load(sys.stdin)["Statement"]))'; done; walk "$ou"; done; }; walk $ROOT
```

To dump one document in full — the instrument for anything no probe can reach ([the battery
runbook](../docs/plan/runbooks/scp-battery.md), "the class the battery cannot reach"), such as confirming
`aws:AssumedRoot` is present in a `GRRESTRICTROOTUSER` condition:

```bash
aws organizations describe-policy --policy-id p-kve97k0o --profile awsds-infra-identity --query 'Policy.Content' --output text | python3 -m json.tool
```

## The policy simulator

`iam simulate-principal-policy` evaluates the organization's policies on the context it is given, and fills
in neither the Region nor the resource's organization. Without them the Region-ceiling SCP, and the perimeter
SCP's `IfExists` conditions on S3 writes, read `explicitDeny` for calls that work. Pass both when the
question is the identity layer's, as the infrastructure user in the role's account:

```bash
ORG=$(aws organizations describe-organization --query Organization.Id --output text)
aws iam simulate-principal-policy --policy-source-arn "arn:aws:iam::${ACC}:role/<role>" \
  --action-names <action> --resource-arns <arn> \
  --context-entries "ContextKeyName=aws:RequestedRegion,ContextKeyValues=us-west-2,ContextKeyType=string" \
  "ContextKeyName=aws:ResourceOrgID,ContextKeyValues=${ORG},ContextKeyType=string"
```

With several resources, read `ResourceSpecificResults`: the top-level `EvalDecision` is the action's over all
of them. A decision with `AllowedByOrganizations: false` and no matched statement is the organization's, and
the identity layer under it is read by giving the context the SCP's carve-out. The measurements are `SUP-008` in
`docs/AWS_SUPPLEMENT.md`.

## Identity Center change alerts

Run in CloudShell on **Management**, as `AWS Control Tower Admin`: the metric filter and the alarm live
there (Stage 1b step 8.3).

Metric:

```
aws cloudwatch get-metric-statistics --namespace AWSDS/Security --metric-name IdentityCenterChangeCount --start-time "$(date -u -d '-6 hours' +%Y-%m-%dT%H:%M:%SZ)" --end-time "$(date -u +%Y-%m-%dT%H:%M:%SZ)" --period 300 --statistics Sum
```

Alarm:

```
aws cloudwatch describe-alarm-history --alarm-name "Identity Center membership and assignment change" --history-item-type StateUpdate --max-records 10 --query 'AlarmHistoryItems[].[Timestamp,HistorySummary]' --output text
```
