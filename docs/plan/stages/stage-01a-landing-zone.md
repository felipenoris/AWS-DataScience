# Stage 1a — Landing zone, accounts and OUs

| | |
|---|---|
| **Status** | **Done 2026-08-09** ([log](../../log/log-stage-01a-landing-zone.md)). It left Control Tower's landing zone in `us-west-2` with every account but `Staging` in its OU, the Management root secured as the break-glass credential with its alarm chain tested on 2026-08-09, member-account root credentials centrally managed, and a USD 50 budget whose alerts and Cost Anomaly Detection were skipped by decision (step 2). `Staging` was deferred on the account quota, and no vend is owed since 2026-09-05: [6b](stage-06b-development-becomes-staging.md) made `Staging` by renaming `Development`. Nothing is owed |
| **Prerequisites** | none outstanding (D1 decided, an e-mail registered for every account this stage creates) |
| **Consumes** | [D1](../decisions/D01-region.md), [D12](../decisions/D12-budget-ceiling.md), [D14](../decisions/D14-supply-chain-account.md), [D16](../decisions/D16-break-glass.md), [D20](../decisions/D20-staging-account.md), [D21](../decisions/D21-development-account.md), [D22](../decisions/D22-data-governance-account.md), [D23](../decisions/D23-ou-structure.md), [D25](../decisions/D25-drop-box-consumer.md), [D26](../decisions/D26-unified-studio.md), [D27](../decisions/D27-catalog-maintenance.md), [D29](../decisions/D29-policy-canary.md), [D32](../decisions/D32-account-factory-sso-user.md), [D33](../decisions/D33-control-tower-admin-user.md), [D34](../decisions/D34-account-vending.md) |
| **Proves** | — |

*Read with [`docs/plan/conventions.md`](../conventions.md) (naming, layout, `[P]`/`[D]`/`[E]`, IAM rules).
The accounts, OUs and users this stage made are described by [`docs/ORGANIZATION.md`](../../ORGANIZATION.md).*

---

**Objective:** a working AWS Organization with the environment accounts and SSO access, so that everything
after this can be done by Terraform without root credentials.

**The second half is 1b, 1c and 1d.** [1b](stage-01b-identity-and-controls.md) carries identity, profiles
and the alarm (its steps 1-6 and 8), [1c](stage-01c-preventive-policies.md) step 7, the policies, and
[1d](stage-01d-org-wide-enablement.md) steps 9 to 12, the audit trail, the Config decision and the org-wide
enablements. The step numbers are the original ones, so `1c step 7` or `1d step 9` names the step it always
did.

---

**Pre-flight: the account quota.** AWS Organizations caps the accounts an organization may hold. Measured on
2026-08-08, the limit was 10, the default, and this stage's set did not fit: an older AWS account that
predates the project (`EXC-01`) holds a slot, so the set was eleven against a cap of ten. An increase to 15
was requested on 2026-08-08 (Service Quotas → AWS Organizations → "Maximum number of accounts", a global
quota filed from `us-east-1`); `aws/cloudshell/management-quotas.sh` still read the applied value 10 and the
request `CASE_OPENED` on 2026-08-15 (`SUP-023`), and `Staging` was deferred. Quota headroom is a standing
item: D34 item 4 keeps slack for a retried provisioning, and a closed account, `Policy Canary` included,
holds its slot for 90 days. Under D35 the recurring consumer is one slot per business unit. Stage 14 is
blocked on the quota, and [`waiting-on-the-user.md`](../waiting-on-the-user.md) tracks it.

**What the deferral leaves owed.** Nothing, since 2026-09-05: no `Staging` vend followed, because
[Stage 6b](stage-06b-development-becomes-staging.md) made the account by renaming `Development` (2026-09-06).
The deferral had owed 1b steps 3, 5 and 6, 1c steps 7.4 and 7.7, and Stage 2 step 3. 6b step 4.2 created
`staging/bootstrap/`, 6b step 5.0 renamed the profile to `awsds-infra-staging`, and
`terraform-live/identity/sso/locals.tf` fills 1b step 3.1's `Staging` cells.

---

**The steps.** Every step ran by hand, by the user.

1. **Secure the Management account root user**, which under D16 is also the break-glass credential; step 5
   is the other half. MFA is on (D16 leaves its type open and records the one-device recovery risk), the
   password is stored offline, in neither this repository nor `secrets/`, and the root holds no access keys,
   ever.
2. **The budget.** A USD 50/month AWS Budget (D12). Its 50/80/100% e-mail alerts and Cost Anomaly Detection
   were skipped by decision on 2026-08-09, so the budget notifies nobody and overspend is discovered by
   looking (D12). The optional budget action that attaches a deny-compute SCP at 100% was not built either;
   it is the only mechanism here that would act unwatched, so it is the first to revisit if the skip is
   undone.
3. **Enable AWS Control Tower** with `us-west-2` as the home Region, which cannot change without redeploying
   the landing zone. It created the `Log Archive` and `Audit` accounts and turned on the organization
   CloudTrail and AWS Config. Of the wizard's OU names, the foundational OU kept `Security` (D23) and the
   additional OU, whose default is `Sandbox`, became `Interactive`: a `Sandbox` OU beside the `Sandbox`
   account would make every sentence about SCPs ambiguous.

   The landing zone also builds and populates an Identity Center directory, with Control Tower's groups and
   permission sets (`AWSAdministratorAccess` among them) and the `AWS Control Tower Admin` user (D33;
   [`ORGANIZATION.md`](../../ORGANIZATION.md), "Identities this project did not create"). The access portal
   URL is recorded in `secrets/emails.md`. That user carries MFA and is the standing owner of Control Tower
   administration (D34).
4. **Vend the accounts through Account Factory**: `Sandbox`, `Development`, `Production`, `Data Governance`,
   `Identity` and `Policy Canary`, on 2026-08-09, with the e-mails in `secrets/emails.md`. `Staging` was
   deferred (pre-flight).
   - **Account Factory cannot be driven from root** (D33 quotes the refusal). The path is access portal →
     `AWS Control Tower Admin` → `AWSAdministratorAccess` on Management → Control Tower → Account Factory.
   - **`SSOUserEmail` grants administrative access to the vended account** (D32). It names the
     infrastructure user on every vend, here and later (D34), so Account Factory adds an assignment to one
     existing Identity Center user. It is never the account's own address, the root the break-glass alarm
     watches, and never another persona (Lesson 9). Updating the provisioned product with a different
     `SSOUserEmail` creates a second Identity Center user and leaves the first in place. The direct
     assignment it leaves is permanent: an account update re-asserts it (D32, amended 2026-09-06).
   - **OUs are created from the Control Tower console.** An OU created in AWS Organizations is not
     registered with Control Tower: Account Factory will not provision into it and the controls do not reach
     its accounts. The tree, per D23, is in [`ORGANIZATION.md`](../../ORGANIZATION.md), "Accounts, OUs and
     axes". `Sandboxes` nests under `Interactive`, so the organization's OU nesting depth is 2.
   - **`Identity` has an OU of its own.** Control Tower refused its vend into the foundational `Security` OU
     on 2026-08-09, and this step had named that fallback. `Security` holds `Log Archive` and `Audit` and
     nothing else; D23 records the refusal and the `Identity` OU's guardrail document, read 2026-08-13.
   - **An account added later is an ordinary event** (D34): `AWS Control Tower Admin` vends it and its
     baseline is code. Account Factory for Terraform (AFT) is not used, on measured cost
     ([`institutional-delta.md`](../institutional-delta.md)).
5. **Break-glass: the procedure and the alarm (D16).** The procedure is
   [`break-glass.md`](../runbooks/break-glass.md), whose §7 is the reference copy of the chain as built.

   **5.0 — The endpoints.** An e-mail address other than the root address (runbook §0) and a mobile number
   for SMS, both registered in `secrets/emails.md` and never copied into this repository.

   **5.1 — What the landing zone delivered.** The CloudWatch log group `aws-controltower/CloudTrailLogs-gcs-gsx`
   (the suffix is this landing zone's) exists only in Management since landing zone 3.0, so the filter sits
   there. The organization trail `aws-controltower-BaselineCloudTrail` is multi-region with global service
   events, a field the console does not show and `aws cloudtrail get-trail` read as
   `IncludeGlobalServiceEvents: true`; root console sign-in is recorded in one of `us-east-1`, `us-east-2`
   or `us-west-2`, and every member account's events reach the same log group (runbook §7). The trail is
   never edited, which would be landing-zone drift; a metric filter is a separate resource.

   **5.2 — The SNS topic.** `awsds-org-break-glass-alerts`, Standard, display name `AWS Break Glass Alert`,
   which SMS requires as its sender prefix. Encryption stays off: under the AWS-managed `aws/sns` key the
   CloudWatch service principal has no `kms:GenerateDataKey`, and the alarm fails to publish, silently;
   encryption needs a customer-managed key with an explicit key policy. Its subscriptions are a confirmed
   e-mail and an SMS number verified as a sandbox destination: the account is in the SNS SMS sandbox, which
   sends only to verified numbers ([`PRICING.md`](../../PRICING.md) carries Brazil's short-code terms). The
   Control Tower topics are not reused (runbook §0).

   **5.3 — The metric filter**, on the log group: the CIS root-usage pattern, which catches any root API
   call, not only `ConsoleLogin`:
   `{ $.userIdentity.type = "Root" && $.userIdentity.invokedBy NOT EXISTS && $.eventType != "AwsServiceEvent" }`.
   Filter `awsds-org-root-activity`, namespace `AWSDS/Security`, metric `RootActivityCount`, value `1`, and
   no default value, so a quiet month costs nothing ([`PRICING.md`](../../PRICING.md)).

   **5.4 — The alarm**, on `AWSDS/Security` / `RootActivityCount`: Sum over 1 minute, threshold ≥ 1, 1 of 1
   datapoints, missing data `notBreaching`, the price of 5.3's empty default value; its action publishes to
   the 5.2 topic. Planned as `awsds-org-root-activity`, it was created as **`AWS Break Glass Alert`**, the
   name the runbook's commands take.

   **5.5 — The test**, on 2026-08-09: a Management root sign-in with no action, then sign-out; the alarm
   arrived on both channels, e-mail and SMS. End to end (CloudTrail, CloudWatch Logs, metric, alarm, SNS)
   takes up to about 15 minutes, and past about 20 it is a failure. The runbook's **Last tested** row carries
   the later tests.

   **5.6 — The record**: the resource names and the test in the log, the date in the runbook's
   **Last tested** row.
6. **Centralized root access management.** Every member account arrives with a root user and a recovery
   e-mail. AWS Organizations removes those credentials centrally and runs the few root-only actions as short
   sessions from Management. It does not touch the Management root, so every member root goes and one root,
   the break-glass, remains (D16).

   **6.0 — The identity**: `AWS Control Tower Admin` → `AWSAdministratorAccess` on Management. A root user
   cannot call `sts:AssumeRoot`, so this and Account Factory (step 4) are the two Management jobs root cannot
   do.

   **6.1 — The order against the `Staging` vend.** An account created after the feature is on has no root
   credentials at all. The point is moot, since no vend followed.

   **6.2 — The feature**, enabled from the IAM console in Management (**Root access management**): both
   capabilities, `Root credentials management` (the deletion) and `Privileged root actions in member
   accounts` (the way back, without which `Allow password recovery` does not exist). `Delegated
   administrator` stays empty and no user holds it (log). Its candidate is the `Identity` account, by D10's
   analogy; it was left empty because the delegation grants root sessions into every account, and
   delegating later is one reversible API call. A page reading `Root access management is disabled` means
   trusted access for `iam.amazonaws.com` is off in Organizations.

   **6.3 — The verification**, from CloudShell in Management: `aws iam list-organizations-features` listed
   `RootCredentialsManagement` and `RootSessions`, and `aws organizations
   list-aws-service-access-for-organization` included `iam.amazonaws.com`. Both answers change on failure,
   which the per-account console view does not (Lesson 13).

   **6.4 — The member credentials.** `Take privileged action` offered no `Delete root credentials` on any
   member account, only `Allow password recovery`: no member account held root credentials, so nothing was
   deleted (log, by 2026-08-09). The console has no bulk action; the per-account CLI path is

   ```bash
   aws sts assume-root --target-principal <account-id> --task-policy-arn arn=arn:aws:iam::aws:policy/root-task/IAMDeleteRootUserCredentials --duration-seconds 900 --region us-west-2
   ```

   then `delete-login-profile`, `delete-access-key`, `delete-signing-certificate` and
   `deactivate-mfa-device` under the returned credentials. `sts:AssumeRoot` has no global endpoint, so
   `--region` is required, and the session lasts at most 900 seconds.

   **6.5 — The alarm on privileged sessions.** Actions inside a privileged root session are logged in the
   target account as `userIdentity.type = "Root"`, so they fire the break-glass alarm; telling one from a
   root sign-in is a correlation with the `AssumeRoot` event ([`break-glass.md`](../runbooks/break-glass.md)
   §7).

   **6.6 — What it costs, and the reversal.** A member account cannot sign in as root or run password
   recovery. Root-only work there is a session of at most 15 minutes from Management under one of five task
   policies: audit credentials, create a root password, delete credentials, unlock an S3 bucket policy,
   unlock an SQS queue policy. S3 MFA Delete needs the account's own root, so Stage 1d step 9 uses Object
   Lock in compliance mode instead. The reversal: `Allow password recovery` on the account, a reset from its
   root inbox, the task, and a deletion again.

   **6.7 — The consequence for 1c step 7.** Control Tower's `AWS-GR_RESTRICT_ROOT_USER` denies `*` where
   `aws:PrincipalArn` matches `arn:*:iam::*:root`, privileged root sessions included, so it is enabled with
   `ExemptAssumeRoot`, which adds `"Null": {"aws:AssumedRoot": "true"}` (`SUP-022`; 1c step 7.7 enabled it
   so).

   **6.8 — The record**, in the log: both capabilities enabled, no delegated administrator, and each member
   account's `Take privileged action` reading.

---

*Stage index: [stages/INDEX.md](INDEX.md) · Plan core: [GENERAL_PLAN.md](../../GENERAL_PLAN.md)*
