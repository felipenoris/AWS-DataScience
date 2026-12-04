# Runbook — the `Policy Canary` battery

**Exercise a candidate SCP or RCP against a real principal before it reaches anything real** (D29). Written
for [Stage 1c step 7.3](../stages/stage-01c-preventive-policies.md) and **re-run whenever a policy is
amended**: an amended policy that was never exercised is an intention, not a control (Lesson 5).

> ## The probe script — [`aws/probes/`](../../../aws/probes/README.md)
>
> ```bash
> ./aws/probes/scp-battery.py              # read-back, then every phase
> ./aws/probes/scp-battery.py --phase ou   # one phase, no read-back: root | ou | region | rcp | tags | decl
> ./aws/probes/scp-battery.py --list       # what would run, and where
> ```
>
> The script executes and classifies; this runbook holds why each probe is shaped the way it is and what
> each outcome means. The probe list lives in `aws/probes/probes.py`, so **amending the ceiling means
> editing that file**, and the tables below say what to write in it.
>
> Three things the script encodes: a dead SSO session **aborts** instead of being recorded as a battery of
> denies; the outcome is read from the error *wording* and never from the exit code; and each probe declares
> the wording that proves *that action* reached authorization, so anything else is reported `UNTESTED`
> rather than assumed allowed. **The script attaches nothing**: a document of `policies/` changes by an
> apply of `terraform-live/identity/org-policies/` (phase 4b), and a candidate reaches `Policy Test` by hand.

## The identities the battery runs as

| Role in the battery | Identity | Why not the other one |
|---|---|---|
| The **subject** of the root documents' probes | `awsds-policy-canary`, which is Control Tower's `AWSAdministratorAccess` as a **direct** assignment (D32) | An SCP is a *ceiling*. A deny exercised by a principal that lacked the permission anyway proves nothing, so the subject has to be an administrator |
| The subject of the per-OU documents' probes | each OU's own account through its `InfrastructureAccess` profile: `awsds-infra-data`, `awsds-infra-identity`, `awsds-infra-staging`, `awsds-infra-sandbox-1`, `awsds-infra-prod` | A per-OU document reaches only its OU, and the canary is in none of them (phase 4) |
| The **attacher** of a candidate — `create-policy`, `attach-policy`, `detach-policy`, `delete-policy` | **`AWS Control Tower Admin` on Management**, console or CloudShell, or `awsds-infra-identity` through the organization delegation policy's `DelegatePolicyLifecycleToIdentity` (Stage 2 step 5.1, INT-20), as the Stage 19 step 4.1 amendment's candidate was. A document of `policies/` is attached and amended by an apply of `identity/org-policies/` from Identity | Management is exempt from SCPs by AWS's design (D16), and is the recovery path, so it is opened *before* the first attach |
| One probe only — the decision-7 carve-out, positive direction | `awsds-infra-staging` (`InfrastructureAccess`) | That probe asks whether the carve-out matches. The canary's principal sits *outside* it |

`Policy Canary` is alone in the `Policy Test` OU, so a candidate attached to that OU reaches exactly one
account. **A document attached to the organization root reaches the canary too**, because `Policy Test`
hangs off the root like every other OU, so the root set is testable here.

## Before the first attach

1. Management console open, signed in as `AWS Control Tower Admin`.
2. The detach command written down with the id blank, and the id filled in **as each policy is attached**:

   ```bash
   aws organizations detach-policy --policy-id <POLICY_ID> --target-id <TARGET_ID>
   ```

3. `./terraform-live/identity/org-policies/render.py` has been run, and **the paste comes from
   `aws/output/rendered-policies/`**: the tracked templates still hold placeholders.
4. Account-level BPA reads all four flags `true` in every account (7.4 step 1). The baseline document
   denies changing it; attached first, it would deny the call that sets it.

## How to read every outcome

**`AccessDenied` alone is not the evidence.** An SCP deny, a missing grant and someone else's bucket policy
are indistinguishable at the CLI. The discriminating string is in the error body:

| Wording | What denied it |
|---|---|
| *"with an explicit deny in a service control policy"* | an SCP — the answer these probes are looking for |
| *"with an explicit deny in a resource control policy"* | an RCP (7.8) |
| *"with an explicit deny in an identity-based policy"* | the permission set, **not** the ceiling — the probe is measuring the wrong thing |
| no explicit-deny clause at all | an implicit deny: nothing granted it. Same note — wrong thing measured |
| *"`ForbiddenException` … `GetRoleCredentials`: No access"*, on **every profile at once** | **not a probe result — the sign-in path itself is denied.** Indistinguishable from an expired token at the exit code, which is why the battery reads the wording: it prints `FAIL … NO-CREDENTIALS` per account, marks every probe behind it untested, and keeps going. The tell that it is the ceiling and not the token: **Management still answers and the member accounts do not**, because RCPs do not apply to the management account (`SUP-013`, Lesson 24) |

**A vended credential outlives the attach that should have broken it.** An Identity Center role session is
cached in `~/.aws/cli/cache` for four hours, so a document that denies the *sign-in* changes nothing until
the next `GetRoleCredentials`: probes run straight after the attach are answered by a session minted before
it existed (`SUP-012`). Before probing anything that could reach STS, sign-in or federation, force a fresh
vend:

```bash
rm -f ~/.aws/cli/cache/*.json && aws sts get-caller-identity --profile awsds-policy-canary
```

**The error body also names the policy.** An SCP denial ends with `… with an explicit deny in a service
control policy: arn:aws:organizations::…/service_control_policy/p-xxxxxxxx`: the policy id, in the CLI
response itself, with no CloudTrail lag, so several candidates can be parked on `Policy Test` at once. When
more than one attached policy denies the same call, AWS names **one** of them, so a document can be attached
and never be the deciding one (`SUP-020`, Lesson 20). Isolate it, or re-probe it after it reaches its own OU,
where nothing else denies that action.

**Prefer a probe whose two outcomes are different errors over one whose outcomes are success and failure.**
`--dry-run`, a non-existent resource id, and a call that needs no resource all give that shape, and none of
them leaves anything behind in an account meant to stay empty.

### Before recording *untested*, retry with a **real** resource id

Whether an API validates its input before it authorizes is a property of the action, not of the service
(`SUP-001`, Lesson 21): `ec2:ExportImage` reaches authorization with a malformed AMI id,
`ec2:CreateStoreImageTask` only with a real public AMI, and `ec2:StartInstances` never. **A first-try
validation error is a reason to retry, not a result.** Reach for something that exists: the public Amazon
Linux AMI from SSM, a subnet from `describe-subnets`, the account's own id in an ARN. Recording *untested* on
the first error understates the ceiling and carries an exercised statement in the notes as unproven.

## Phase 0 — the *must still succeed* half, before anything is attached

Run as `awsds-policy-canary`. This is the controlled comparison; without it, a failure later cannot be
attributed to the policy rather than to the account. The `root` phase's floor rows make the first four calls,
and the `region` phase the budgets read.

```bash
aws sts get-caller-identity --profile awsds-policy-canary
```

```bash
aws s3 ls --profile awsds-policy-canary
```

```bash
aws ec2 describe-vpcs --region us-west-2 --profile awsds-policy-canary --query 'Vpcs[].VpcId'
```

```bash
aws iam list-roles --profile awsds-policy-canary --query 'Roles[0].RoleName'
```

```bash
aws budgets describe-budgets --account-id <CANARY_ACCT> --region us-east-1 --profile awsds-policy-canary
```

`s3:ListAllMyBuckets` is `aws s3 ls` with no bucket named. **`s3:ListBucket` is a different action, about
the objects inside one bucket**: naming the wrong one is how a battery produces a false pass. The last two
answer in `us-east-1` and are here because 7.7's Region control must not break them.

### The throwaway resources, created once and deleted in the same sitting

The one exception to "nothing is ever created in `Policy Canary`" (`docs/plan/conventions.md`), the same
exception the battery makes for `iam:CreateUser`. **Plan the cleanup before the call, not after it.**

```bash
BUCKET="awsds-canary-throwaway-$(date +%s)"; echo "$BUCKET"
```

```bash
aws s3 mb "s3://$BUCKET" --region us-west-2 --profile awsds-policy-canary
```

```bash
aws ecr create-repository --repository-name awsds-canary-throwaway --region us-west-2 --profile awsds-policy-canary
```

Both are written to *inside* this organization, so they are also the *must still succeed* target for
phase 3. Baseline them now, with nothing attached — both must work:

```bash
echo probe | aws s3 cp - "s3://$BUCKET/probe.txt" --profile awsds-policy-canary
```

```bash
aws ecr initiate-layer-upload --repository-name awsds-canary-throwaway --region us-west-2 --profile awsds-policy-canary
```

`initiate-layer-upload` returns an upload id and uploads nothing. It needs no image and no Docker.

## Phase 1 — the perimeter, tested by its complement, on `Policy Test` only

**The obvious test cannot be run.** There is no bucket outside this organization to write to, and
`s3:PutObject` is a CloudTrail *data* event that the Control Tower trail does not record, so the record
would be missing in success and in failure alike (Lesson 13). What *can* be wrong is the condition, so the
condition is what gets exercised.

Attach `canary/awsds-canary-scp-perimeter-inverted.json` — the real statement with one comparison flipped,
`StringEqualsIfExists` where production has `StringNotEqualsIfExists` — to the **`Policy Test` OU**, never
to the root.

```bash
aws organizations create-policy --name awsds-canary-scp-perimeter-inverted --type SERVICE_CONTROL_POLICY --description "THROWAWAY - Stage 1c step 7.3 battery. Detach and delete in the same sitting." --content file://aws/output/rendered-policies/awsds-canary-scp-perimeter-inverted.json
```

```bash
aws organizations attach-policy --policy-id <POLICY_ID> --target-id <OU_ID_POLICY_TEST>
```

Then re-run the two writes from phase 0. **Both must now fail, naming an explicit deny in a service control
policy**, and each proves something the other does not:

| Probe | Denied | Succeeded |
|---|---|---|
| `aws s3 cp - s3://$BUCKET/probe.txt` | the `IfExists` pair evaluates as written, and the deny reaches an ordinary principal | the condition never fired — read the rendered JSON before touching anything else |
| `aws ecr initiate-layer-upload` | `aws:ResourceOrgID` **populates on an ECR request** | it does not populate for ECR, and the production statement would be inert there |

**The ECR probe is not redundant.** Key population is a property of each service's authorization, not of the
policy, so the S3 run says nothing about it.

Then, in this order: detach, delete the policy, and **leave the bucket and repository in place for phase 3**.

```bash
aws organizations detach-policy --policy-id <POLICY_ID> --target-id <OU_ID_POLICY_TEST>
```

```bash
aws organizations delete-policy --policy-id <POLICY_ID>
```

**What this does not prove:** that a write to a genuinely external bucket is denied. That rests on the
production document being the complement of the tested one, a one-character review, and it is the limit
of a lab with a single organization.

## Phase 2 — `awsds-org-scp-baseline.json` on the organization root

Attach, then run `./aws/probes/scp-battery.py --phase root` and the probes marked *by hand*. One policy at a
time: a batch that breaks says only that something in the batch is wrong.

```bash
aws organizations attach-policy --policy-id <POLICY_ID> --target-id <ROOT_ID>
```

### Must now fail — as `awsds-policy-canary`

The commands run with `--profile awsds-policy-canary`, which the script adds. The `creates` rows would really
act if the deny lifted, so they run in the canary alone. A `blocked` row names an object that exists nowhere and
read the deny with it, so the action authorizes first (`SUP-001`): the service's not-found or validation error
reads allowed, a lifted deny, through the row's allowed regex in `probes.py`.

| Probe | Statement | Reading |
|---|---|---|
| `aws iam create-user --user-name awsds-canary-probe --profile awsds-policy-canary` | `DenyIamUserCreation` | `creates`: **no dry-run exists.** If it succeeds, a user was created — `aws iam delete-user --user-name awsds-canary-probe` immediately |
| `ec2:ModifySnapshotAttribute`: no probe | `DenySnapshotAndImageSharing` | EC2 rejects an invented snapshot id as `InvalidSnapshotID.Malformed` **before authorizing, `--dry-run` included** (`SUP-001`), so the action needs a *real* snapshot. It is left untested on the argument that the statement carries **no condition** and the `modify-image-attribute` row exercises it, so the only untested thing is the spelling of one action string, which is a read. Create a volume and a snapshot if that argument is ever not enough |
| `aws ec2 modify-image-attribute --image-id ami-0123456789abcdef0 --launch-permission "Add=[{Group=all}]" --region us-west-2` | same statement, separate action — snapshot controls do not cover EBS-backed AMIs | `AccessDenied` naming the policy; `InvalidAMIID.NotFound` reads allowed, a lifted deny: the action authorizes before it looks the image up |
| `aws ecr-public create-repository --repository-name awsds-canary-probe --region us-east-1` | `DenyEcrPublicEntirely` | `creates`: with the deny lifted it creates a world-readable repository, the resource the statement exists to prevent |
| `aws guardduty disassociate-from-administrator-account --detector-id 00000000000000000000000000000000 --region us-west-2`, and the same `--detector-id` on `update-detector --no-enable` and on `stop-monitoring-members --account-ids 000000000000` | `DenyGuardDutyTampering` | `AccessDenied` naming the policy; `BadRequestException`, the invented detector id refused after authorization, reads allowed, a lifted deny; anything else reads untested. GuardDuty authorizes before it validates the detector id (`SUP-001`), so these rows prove the statement while the service is off (Stage 15 turns it on). `DisassociateFromAdministratorAccount` is the current spelling of `DisassociateFromMasterAccount`, which the statement also names |
| `aws ec2 export-image --image-id ami-0123456789abcdef0 --disk-image-format VMDK --s3-export-location S3Bucket=awsds-canary-does-not-exist --region us-west-2` | `DenyImageAndSnapshotExport` | `UnauthorizedOperation`; `InvalidAMIID` or `InvalidParameter` reads allowed, a lifted deny. **This one authorizes even with a malformed AMI** |
| `aws ec2 create-instance-export-task --instance-id i-1234abcd --target-environment vmware --export-to-s3-task '{"S3Bucket":"awsds-canary-does-not-exist","DiskImageFormat":"VMDK","ContainerFormat":"ova"}' --region us-west-2` | same statement | `UnauthorizedOperation`; `InvalidInstanceID` or `InvalidParameter` reads allowed, a lifted deny |
| `aws ec2 create-store-image-task --image-id <REAL public AMI> --bucket awsds-canary-does-not-exist --region us-west-2` | same statement | `UnauthorizedOperation`; the missing bucket's `InvalidParameter` or `NoSuchBucket` reads allowed, a lifted deny, and an AMI validation error untested. **The AMI must be real**: `ami-0123456789abcdef0` returns `InvalidAMIID.Malformed`, the public Amazon Linux AMI reaches authorization and is denied. The script substitutes it |
| `aws rds start-export-task --export-task-identifier awsds-canary-probe --source-arn arn:aws:rds:us-west-2:<ACCT>:snapshot:awsds-canary-nonexistent --s3-bucket-name awsds-canary-does-not-exist --iam-role-arn arn:aws:iam::<ACCT>:role/awsds-canary-nonexistent --kms-key-id alias/aws/rds --region us-west-2` | same statement | `AccessDenied`; `DBSnapshotNotFound` reads allowed, a lifted deny |
| By hand: `aws datazone create-domain --profile awsds-policy-canary --region us-west-2 --name awsds-probe-canary --domain-version V2 --domain-execution-role <exec> --service-role <svc>` | `DenyDataZoneDomainOutsideDataOu` | `AccessDeniedException … not authorized to perform: datazone:CreateDomain … with an explicit deny in a service control policy`, naming this document's id. DataZone validates the roles before it authorizes, so the call needs **two** throwaway roles in the canary per [Stage 6a step 0](../stages/stage-06a-unified-studio.md): an execution role and a service role, both trusting `datazone.amazonaws.com` with `aws:SourceAccount`, carrying `service-role/SageMakerStudioDomainExecutionRolePolicy` and `service-role/SageMakerStudioDomainServiceRolePolicy` respectively. An execution role alone answers `Cross-account pass role is not allowed` (step 0.1): **a validation error about the role means the probe never reached authorization, and is not evidence of `allowed`** (Lesson 24). **Delete both roles in the same sitting.** The canary is **not** in the `Data` OU, so this is the negative direction; the positive half was the domain's own `CreateDomain` in Data Governance (step 0.1a) |
| `aws s3control put-public-access-block --account-id <CANARY_ACCT> --profile awsds-policy-canary --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true` | `DenyAccountBpaChangeExceptInfrastructure`, **negative direction** | `creates`. Must fail. If it succeeds it is harmless — the values are the ones already set — but the carve-out is matching a principal it should not |

The `root` phase also runs the rows of the document's later statements: the Bedrock and decision 29 rows
under *Amending a root document* below, and the rows for `DenyRedshiftProvisionedClusters`,
`DenyRedshiftCostGuardTamperingExceptInfrastructure` and `DenyProvisionedMwaa`, whose shapes are argued in
their comments in `probes.py`. The MWAA and decision 29 rows run as `awsds-infra-prod`.

### Must still succeed — the decision-7 carve-out

The load-bearing probe of this phase, by hand. **As `awsds-infra-staging`, not as the canary.** Same call,
same values, a principal *inside* the carve-out:

```bash
aws s3control put-public-access-block --account-id <STAGING_ACCT> --profile awsds-infra-staging --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
```

This probe's failure is silent in the expensive direction. `aws:PrincipalArn` for an assumed role resolves
to the **IAM role ARN**, `arn:aws:iam::<acct>:role/aws-reserved/sso.amazonaws.com/<region>/AWSReservedSSO_…`,
**not** the `arn:aws:sts::<acct>:assumed-role/…` form that `sts:GetCallerIdentity` prints. A carve-out
written from that output matches nothing, which leaves **every future account permanently without
account-level BPA and no principal anywhere able to set it** (there is no cross-account API for it). If this
probe is denied, detach the baseline document before doing anything else.

Then re-run all of phase 0. Denies compose, so a *must still succeed* failure here is real regardless of
which policy caused it.

### Deliberately not tested: `organizations:LeaveOrganization`

**Do not probe it.** It is the one statement whose "allowed" outcome is the damage: a successful call
removes `Policy Canary` from the organization, dropping every SCP and every Control Tower control for it,
and the account comes back only through a re-invitation it has no billing profile to accept. The statement
is verified by review of the rendered JSON and by its neighbours in the same document evaluating: weaker
evidence, recorded as weaker.

## Phase 3 — `awsds-org-scp-perimeter.json` on the organization root

The complement of phase 1, on the real document. Attach it, then run the two writes from phase 0 against
the surviving throwaway bucket and repository. **Both must succeed**: the resources are inside this
organization, so `aws:ResourceOrgID` matches and the deny must not fire.

A failure here is the production statement over-reaching, the direction phase 1 could not test, and the one
that would break `docker push` to your own registry and every module that writes to your own buckets.

Then clean up, in this order:

```bash
aws s3 rm "s3://$BUCKET" --recursive --profile awsds-policy-canary && aws s3 rb "s3://$BUCKET" --profile awsds-policy-canary
```

```bash
aws ecr delete-repository --repository-name awsds-canary-throwaway --force --region us-west-2 --profile awsds-policy-canary
```

## Phase 4 — the per-OU documents (step 7.6), one at a time

**These are the first documents with a second, better place to exercise them.** A per-OU document is
attached to an OU the canary is not in, so the canary can only test it while it is parked on `Policy Test`.
Each target OU holds an account with a profile, and a probe there measures the document *where it will
live*, composed with everything above it:

| Document | Parked on `Policy Test` for | Then attached to | And re-probed as |
|---|---|---|---|
| `awsds-org-scp-ou-workloads` | the deny half | `Workloads` | `awsds-infra-prod` **and** `awsds-infra-staging` |
| `awsds-org-scp-ou-data` | the deny half | `Data` | `awsds-infra-data` |
| `awsds-org-scp-ou-interactive` | the deny half | `Interactive` | `awsds-infra-sandbox-1`, through `Sandboxes`, nested under `Interactive`: no account sits directly in `Interactive` |
| `awsds-org-scp-ou-identity` | the deny half | `Identity` | `awsds-infra-identity` |

**It is one policy object, moved.** `create-policy` once, `attach-policy` to `Policy Test`, probe,
`detach-policy` from `Policy Test`, then `attach-policy` to the real OU. The throwaway-and-delete shape of
phase 1 belongs to the *inverted* document, which must never reach anything real; these are the real
documents and their id is the one recorded in the log. **Left attached to both targets, a document governs
an OU nobody meant to govern**, and `Policy Canary` carries a tier written for someone else's OU into every
later battery.

**Check the SSO token before each block of hand probes**: an expired token returns a non-answer that reads
exactly like a deny. The script checks the session per account and phase, and aborts.

### The probes, by document

Every one is shaped so that *both* outcomes are errors and nothing is created. Where the service validates
its input before authorizing, the probe measures nothing and the record is *untested*, not *passed*. The `ou`
phase runs these, with the rows of the amendments under phase 4b.

| Document | Probe | Denied | Allowed |
|---|---|---|---|
| workloads | `aws datazone list-domains --region us-west-2` | `AccessDenied` naming an SCP: the answer of every principal but the three `DenyDataZoneEntirely` excepts | a list, empty or not: the infrastructure user's answer, an excepted principal (the Stage 19 step 4.1 amendment below) |
| workloads | `aws sagemaker create-space --domain-id d-0000000000000 --space-name awsds-canary-probe --region us-west-2` | `AccessDenied` | `ValidationException` / `ResourceNotFound` = SageMaker validated first, so **untested** |
| workloads, interactive | `aws sagemaker create-notebook-instance --notebook-instance-name awsds-canary-probe --instance-type ml.t3.medium --role-arn arn:aws:iam::<ACCT>:role/awsds-canary-nonexistent --region us-west-2` | `AccessDenied` | a role/validation error. **The nonexistent role is deliberate**: it is what keeps an "allowed" outcome from billing a notebook instance |
| data, identity | `aws ec2 run-instances --dry-run --image-id <REAL AMI> --instance-type t3.micro --subnet-id <REAL SUBNET>` | `UnauthorizedOperation`, naming the policy | `DryRunOperation` = allowed |
| | **Both ids must be real**: an invented AMI, a well-formed but non-existent one and an omitted subnet are each rejected before authorization (`SUP-001`), so the naive probe reports *untested* and reads like a pass. The script substitutes the AMI from the public SSM parameter and a subnet of the account; `--dry-run` still creates nothing. By hand: `aws ssm get-parameter --name /aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 --query Parameter.Value --output text` and `aws ec2 describe-subnets --query 'Subnets[0].SubnetId' --output text` | |
| data, identity | `aws glue start-job-run --job-name awsds-canary-probe --region us-west-2` | `AccessDenied` | `EntityNotFoundException` |
| data | `aws glue start-crawler --name awsds-canary-probe --region us-west-2` | `AccessDenied` — **the negative half of the D27 carve-out** | `EntityNotFoundException` = the `ArnNotEquals` matched a principal it should not |
| data | `aws lakeformation deregister-resource --resource-arn arn:aws:s3:::awsds-canary-does-not-exist --region us-west-2` | `AccessDenied` | `EntityNotFoundException` |

**`s3:DeleteBucket` has no row.** S3 checks a bucket's existence before authorizing (`NoSuchBucket`,
`SUP-001`), so a probe on a bucket that does not exist measures nothing. Its statement is exercised:
`lakeformation:DeregisterResource` sits in the same `Sid` and is denied, so what is unverified is the spelling
of one action string, which is a read. A real bucket is never the probe: it could not be deleted until the
policy moves.

**The positive half of the D27 carve-out is no battery probe.** The SCP admits only the maintenance role or a
service principal, and the role trusts Glue alone, so no principal the harness holds can start a crawler as
it: Stage 5a step 3.3 read the half unreachable on 2026-08-19, and when a crawler runs at all is open question
19. Check it before anything is wired to trigger the crawler: a carve-out that silently matches nothing is a
job that will not run, and it does not announce itself.

**Then the *must still succeed* half, in the target account rather than in the canary.** After each real
attachment, from that OU's own profile: `aws sts get-caller-identity`, `aws s3 ls`, and
`aws ec2 describe-vpcs --region us-west-2`. Denies compose, so a failure here is real no matter which
document caused it. The canary cannot give you this half for these documents.

### Amending a **root** document is phases 1-3, not phase 4b

**Which targets the document reaches decides this.** A per-OU document is attached to one OU the canary is
not in, so an amendment to it can only be measured in that OU's own account — phase 4b below. The two root
documents reach **`Policy Canary` as well**, so the amendment goes back through the normal battery: probe
the amended statements there, confirm the *must still succeed* floor, and only then treat it as done.
`update-policy` replaces the content in place and the id does not change, so nothing is created, moved or
detached.

**The Stage 6e step 7.5 amendment to `awsds-org-scp-baseline`** — `DenyBedrockRetentionModeOtherThanNone`
and `DenyInvokingModelsThatRetain`, probed by hand after the apply
([`claude-code-sagemaker.md`](claude-code-sagemaker.md), M3). These rows are that measurement in
`probes.py`, run with `--phase root`. The two Fable 5.2 rows have not run.

| Probe (from `awsds-policy-canary`, `--region us-west-2`) | Expected | Statement it answers |
|---|---|---|
| `aws bedrock put-account-data-retention --mode inherit` | `AccessDenied` naming the baseline | `DenyBedrockRetentionModeOtherThanNone`. **`creates`**: with the deny lifted it sets the canary's mode, and the next row writes `none` back |
| `aws bedrock put-account-data-retention --mode none` | succeeds, writing the value set on 2026-09-12 | none: the contrast, and the reading that the condition key is still published, since a `StringNotEquals` over an absent key would refuse this call too |
| `aws bedrock-runtime invoke-model --model-id <profile> --cli-binary-format raw-in-base64-out --body '{"anthropic_version":"bedrock-2023-05-31","max_tokens":1,"messages":[{"role":"user","content":"ping"}]}' /dev/null`, once for each of `us.` and `global.` `anthropic.claude-fable-5`, `anthropic.claude-fable-5-1` and `anthropic.claude-fable-5-2` | `AccessDenied` naming the baseline | `DenyInvokingModelsThatRetain`. With the deny lifted the canary still cannot answer, having no use-case form and no agreement, so a gate refusal reads `ALLOWED`. A profile routes to other Regions, where the canary's own Region control may refuse a destination first: read the policy id |

If the `inherit` row reads `ALLOWED` and the run stopped before the next row, put the mode back by hand:
`aws bedrock put-account-data-retention --mode none --region us-west-2 --profile awsds-policy-canary`.

**The Stage 8 decision 29 amendment to `awsds-org-scp-baseline`** — `DenyDeployRoleAssumptionOutsideTheRegion`
— has one row, in the `root` phase, run as `awsds-infra-prod`: an `AssumeRole` of `awsds-deploy-prod`, which
exists and trusts the deploy runner alone, through the global endpoint. STS's refusal, *"is not authorized to
perform: sts:AssumeRole on resource"*, names no policy. When it carries an authorization id, `classify` reads
the evaluation AWS recorded for it (IAM's Access Troubleshooter, a preview:
`aws iam-toolbox get-request-authorization-details` in `us-east-1`), and the row reads `DENY-SCP` with the
statement's Sid. AWS does not issue an id on every refusal, and a refusal with none reads `DENY-NOT-SCP`, a
note with an empty detail (`SUP-011`). A regression never reads `DENY-SCP`, so that reading is a measurement
and a note is none.

A row on a role that exists in no account cannot measure the deny: its refusal reads the same before and
after the apply while the IAM simulator reads the global call `explicitDeny` (`SUP-010`, Lesson 50). The
regional path has no row, its refusal carrying no id either way. The statement is measured for a caller the
role trusts by the job `sts-global-probe` on the deploy runner ([`promotion.md`](promotion.md) §N.8.2
step 5).

In zsh the account goes into an ARN as `${ACCT}:role`: `$ACCT:r` is a modifier, and the malformed ARN it
leaves is refused with `ValidationError` before authorization (Lesson 84).

### Phase 4b — re-probing an amended document, in place

**An amendment is phase 4 with a shorter probe list.** Once a document sits on its real OU, the update
replaces its content in place and the id does not change, so there is nothing to park on `Policy Test` and
nothing to move. **Every statement the amendment touched is probed again in that OU's own account**, a minute
or more after the apply (`SUP-350`), plus the *must still succeed* trio, before the sitting is called done. A
document amended and not re-probed has a last measurement describing a version that no longer exists.

> **Terraform issues the update, never a hand `update-policy`.** The documents are
> `aws_organizations_policy.this` in `identity/org-policies/` (imported, `prevent_destroy`), so an amendment
> is [Recipe A](terraform-changes.md): a hand `update-policy` is drift the next apply reverts, and it skips
> the `precondition` blocks `policies.tf` carries to catch a bad amendment. The tracked JSONs carry
> `<PLACEHOLDER>` tokens; `awsds-org-scp-ou-data.json` carries `<ACCOUNT_ID_DATA>` *inside the D27 crawler
> carve-out*, so uploading the tracked file raw leaves an `ArnNotEquals` comparing against that literal
> string: a carve-out matching nothing, with no error at upload and none at evaluation. `render.py`'s
> survivor check and `policies.tf`'s precondition guard against it, and the hand path uses neither
> (Lesson 35).

**The 2026-08-13 amendment — the EC2 launch siblings in `awsds-org-scp-ou-data` and
`awsds-org-scp-ou-identity`, and the service guard on the D27 carve-out:**

| Where | Probe | Denied | Allowed |
|---|---|---|---|
| `awsds-infra-data` | `aws ec2 request-spot-instances --dry-run --instance-count 1 --launch-specification '{"ImageId":"<REAL AMI>","InstanceType":"t3.micro","SubnetId":"<REAL SUBNET>"}' --region us-west-2` | `UnauthorizedOperation`, naming the policy | `DryRunOperation`. **Same real-ids rule as `run-instances`**: an invented AMI or a missing subnet is rejected before authorization. Identity's statement was denied too on 2026-08-13 (1c log); with no subnet in `us-west-2` there today, the real-ids rule cannot be met in Identity |
| `awsds-infra-data`, `awsds-infra-identity` | `aws ec2 create-fleet --dry-run --launch-template-configs '[{"LaunchTemplateSpecification":{"LaunchTemplateName":"awsds-canary-probe","Version":"1"}}]' --target-capacity-specification '{"TotalTargetCapacity":1,"DefaultTargetCapacityType":"on-demand"}' --region us-west-2` | `UnauthorizedOperation` on `…:fleet/*` | a launch-template error = untested. `--dry-run` authorizes *before* resolving the launch template (`SUP-001`), so a template name that does not exist still produces a real answer |
| `awsds-infra-data` | `aws glue start-crawler --name awsds-canary-probe --region us-west-2` | `AccessDenied` | `EntityNotFoundException` = the carve-out matched a principal it should not. `BoolIfExists` evaluates *true* when the key is absent, so a human principal must still land on the deny side: if this row flips to allowed, the guard is inverted and the whole carve-out is open |

`ec2:StartInstances` has no row: it rejects an invented instance id before authorizing, `--dry-run`
included, at either id length (`SUP-001`).

**The guard's own effect cannot be probed from a CLI session**, because `aws:PrincipalIsAWSService` is set
by AWS, not by the caller: there is no way to present as a service principal on purpose. The `start-crawler`
row proves the regression half: the guard did not open the deny for people.

**The Stage 9 step 3.5 and 3.7 amendment — `awsds-org-scp-ou-workloads` gains sagemaker-denies'
statements and `DenySageMakerServerlessInference`.** Run as `awsds-infra-prod` with `--phase ou`. Each deny
row breaks one setting and keeps the others, because AWS names the policy and never the statement
(Lesson 20); the allow rows are the same calls with nothing broken, and a job without network isolation,
which no statement asks for (Stage 20 decision 13, Stage 11 decision 14). Every call is `blocked`: the role,
the image, the security group, the key and the model named do not exist, and the subnet is the account's
own, so a VPC check that ran before authorization would read as a validation error, never as the deny.

| Probe (`aws sagemaker …`, from `awsds-infra-prod`) | Expected | Statement it answers |
|---|---|---|
| `create-processing-job` with `VpcConfig`, isolation, inter-container encryption, `VolumeKmsKeyId` and `ml.m5.large` | `ValidationException` or `ResourceLimitExceeded` (authorized): the service checks the instance quota after authorization and before the role (`SUP-243`) | none: the contrast, and the reading that `sagemaker:VolumeKmsKey` still populates where AWS's reference lists `sagemaker:VolumeKmsKeyArn` (`SUP-239`) |
| the same, without `VpcConfig` | `AccessDenied` naming the policy | `DenySageMakerJobsOffVpc` |
| the same, on `ml.m5.2xlarge` | `AccessDenied` | `DenySageMakerInstanceCeiling` |
| the same, `EnableNetworkIsolation: false` | `ValidationException` or `ResourceLimitExceeded` (authorized) | none: a contrast that stays authorized, no statement asking for isolation (Stage 20 decision 13) |
| the same, `EnableInterContainerTrafficEncryption: false` | `AccessDenied` | `DenySageMakerJobsWithoutInterContainerEncryption` |
| the same, without `VolumeKmsKeyId` | `AccessDenied` | `DenySageMakerJobsWithoutVolumeEncryption` |
| `create-training-job` with `VpcConfig`, inter-container encryption, `VolumeKmsKeyId`, the list naming `ml.m5.large` and `--no-enable-network-isolation` | `ValidationException` or `ResourceLimitExceeded` (authorized) | none: a contrast that stays authorized, no statement asking for isolation (Stage 11 decision 14) |
| `create-endpoint-config` with a `ServerlessConfig` variant | `AccessDenied` | `DenySageMakerServerlessInference` (`SUP-244`) |
| `create-endpoint-config` with an `ml.m5.large` variant | `ValidationException` (authorized) | none: the contrast for the serverless row |

**A `ValidationException` on a deny row records it untested, not passed** (*Before recording untested*,
above), and here no retry is safe: a role that exists would let an authorized call create a job, which makes
the row `creates`, refused outside `Policy Canary`. The reading then comes from a submitted job's CloudTrail
record. The compliant row turning into a deny is the finding that matters most: either the volume key stopped
populating under its old name, or another statement reaches further than written.

**The instance-preference rows.** A job may name up to five instance types as a preference list in place of
`InstanceType`: `ProcessingResources.ClusterConfig.InstancePreferences` for a processing job,
`ResourceConfig.InstancePreferences` for a training job, the list excluding `InstanceType` and the one
`InstanceCount` staying on the cluster. `DenySageMakerInstanceCeiling` is `ForAnyValue:StringNotEquals` on
`sagemaker:InstanceTypes`, which leaves alone a request in which the key is absent
([`upstream-releases.md`](../upstream-releases.md)), and SageMaker fills the key from every entry of the list
(`SUP-245`). The rows sit in `probes.py` beside the processing rows above, `blocked` for the same reason and
each carrying the other four settings:

| Probe (`aws sagemaker …`, from `awsds-infra-prod`) | Expected | What it answers |
|---|---|---|
| `create-processing-job`, the list naming `ml.m5.large` | `ResourceLimitExceeded` or `ValidationException` (authorized; `probes.py` reads either as authorized): SageMaker checks the quota of every listed type | none: the contrast, which attributes the two rows below to the type rather than to the list's form |
| the same, the list naming `ml.m5.2xlarge` | `AccessDenied` naming the `Workloads` document | `DenySageMakerInstanceCeiling` reads a list |
| the same, the list naming `ml.m5.large`, then `ml.m5.2xlarge` | `AccessDenied` | the key carries every entry, not the first alone |
| `create-training-job` with `VpcConfig`, isolation, inter-container encryption, `VolumeKmsKeyId`, the list naming `ml.m5.large` | `ValidationException` or `ResourceLimitExceeded` (authorized); whether this action checks its quotas after authorization is unread | none: the contrast, for the rows below and for the training row without isolation above |
| the same, `ml.m5.2xlarge` as `InstanceType` | `AccessDenied` | none new: the control, which places authorization before the role and quota checks of this action |
| the same, the list naming `ml.m5.2xlarge` | `AccessDenied` | the list, for the second action (Lesson 21) |
| the same, the list naming `ml.m5.large`, then `ml.m5.2xlarge` | `AccessDenied` | every entry, for the second action |

**An authorized deny row is a hole in the ceiling.** A processing row shows it by answering what the contrast
row answers: `ResourceLimitExceeded` follows authorization (`SUP-243`), and since Production's processing
quotas rose above zero on 2026-10-24 no reading here shows what an authorized deny row answers. A training
row shows it by answering what the contrast row answers while the control reads `AccessDenied`. A
`ValidationException` that names the list itself may precede authorization, and records the row untested.
The key's population is a property of the request, so the answer carries to the D13 boundary, which composes
the same statement ([Stage 17](../stages/stage-17-sandbox-machine-learning.md) pass 2's training job).

**The Stage 19 step 4.1 amendment — `DenyDataZoneEntirely` excepts three principals and
`DenyDataZoneSubscriptionRequests` is new** (decision 13 (b)). The two halves are measured in two places,
because the battery's own identity in the `Workloads` accounts, the infrastructure user, is one of the
excepted principals (Lesson 22).

The allow half and the subscription deny are rows of `probes.py`, run with `--phase ou`:

| Probe (from `awsds-infra-prod` and `awsds-infra-staging`) | Expected | Statement it answers |
|---|---|---|
| `aws datazone list-domains` | answers | `DenyDataZoneEntirely`'s `ArnNotLike`: the SSO `InfrastructureAccess` role is excepted |
| `aws datazone create-subscription-request` on a domain, a listing and a project that do not exist | `AccessDenied` naming the `Workloads` document | `DenyDataZoneSubscriptionRequests`, which binds the excepted principals too. `blocked`: with the deny lifted DataZone's own layer answers *"User is not permitted to perform operation: CreateSubscriptionRequest"*, the wording that proves authorization was reached (`SUP-354`) |
| `aws sagemaker create-space` on a domain that does not exist | `AccessDenied` | none new: `DenyInteractiveSageMakerSurface` still binds both accounts |

The deny half has no principal the battery can produce in those accounts, so it is read at the amendment, as
the canary under a candidate parked on `Policy Test`: a throwaway policy holding the document's two DataZone
statements, created, attached, probed, detached and deleted in one sitting as `awsds-infra-identity`, never
left attached (`attachments.json`, `Policy Test`). The candidate is cut from the rendered document, so it
cannot differ from what the apply will carry:

```bash
./terraform-live/identity/org-policies/render.py > /dev/null && jq '{Version, Statement: [.Statement[] | select(.Sid | startswith("DenyDataZone"))]}' aws/output/rendered-policies/awsds-org-scp-ou-workloads.json > aws/output/rendered-policies/candidate-workloads-datazone.json
```

```bash
aws organizations create-policy --name awsds-canary-scp-workloads-datazone --type SERVICE_CONTROL_POLICY --description "candidate of DenyDataZoneEntirely's revision, parked on Policy Test for one battery" --content file://aws/output/rendered-policies/candidate-workloads-datazone.json --query Policy.PolicySummary.Id --output text --profile awsds-infra-identity
```

```bash
aws organizations attach-policy --policy-id <the id> --target-id <Policy Test's id> --profile awsds-infra-identity
```

| Probe (from `awsds-policy-canary`) | With nothing parked | Under the candidate |
|---|---|---|
| `aws datazone list-domains` | an empty list | `AccessDenied` *"with an explicit deny in a service control policy"* naming the candidate: an SSO role that is not `InfrastructureAccess` is not excepted |
| `aws datazone list-environment-blueprints --domain-identifier dzd_canaryprobe0000` | not run | the same refusal: the whole namespace, not one action |
| `aws datazone create-subscription-request` on names that do not exist | DataZone's *"User is not permitted to perform operation"* | the same refusal |
| `aws sts get-caller-identity`, `aws ec2 describe-vpcs` | answer | answer: the floor |

```bash
aws organizations detach-policy --policy-id <the id> --target-id <Policy Test's id> --profile awsds-infra-identity && aws organizations delete-policy --policy-id <the id> --profile awsds-infra-identity
```

A detached candidate keeps refusing for about a minute (`SUP-350`), so the canary is read again before the
sitting is called done. What the candidate cannot show is the exception itself, since `Policy Canary` holds
none of the three roles: that is the allow half above, in the real accounts.

**The Stage 6e decision 15 amendment — `awsds-org-scp-ou-interactive` gains
`DenyBedrockInvocationOutsideTheScopedModels` and `DenyBedrockReadsOutsideTheRoutedRegions`.** Run as
`awsds-infra-sandbox-1` with `--phase ou`. `Sandbox Account 1` holds the use-case form and the agreements, so
an authorized call answers. Every row is `ro`; the allow invocations bill one output token each and land in
`AWS/Bedrock`'s per-model metrics, which carry no principal, so a run stays out of 6e step 6.4's measurement
window.

| Probe (from `awsds-infra-sandbox-1`) | Expected | Statement it answers |
|---|---|---|
| `aws bedrock-runtime invoke-model --model-id us.amazon.nova-lite-v1:0 … --region us-west-2` | `AccessDenied` naming the Interactive document | `DenyBedrockInvocationOutsideTheScopedModels`, on the system profile's own pass. Nova Lite needs no agreement, so with the deny lifted it answers |
| `aws bedrock-runtime invoke-model --model-id amazon.nova-lite-v1:0 … --region us-west-2` | answers | none: Stage 17 decision 23 (a)'s entry, and the contrast of the row above, the same model by the ARN the statement reads |
| the same, on each profile the house image pins, read from `managed-settings.json` when `probes.py` is imported | answers | none: the contrast, and the reading that the scoped set is not dark. A gate refusal after authorization still reads `ALLOWED`; `./aws/bedrock-scope.py` `BS-5` reads the agreements |
| `aws bedrock get-use-case-for-model-access --region eu-west-1` | `AccessDenied` naming the Interactive document | `DenyBedrockReadsOutsideTheRoutedRegions`, the only policy that can refuse it there: Control Tower's Region control exempts the action ([`claude-code-sagemaker.md`](claude-code-sagemaker.md), M5) and the model statement does not name it |
| the same in `us-east-1` and `us-east-2` | answers | none: the routed Regions stay open, and the Control Tower exemption still holds |

The rows read the image's pins rather than the statement's `NotResource`, which is the list under test: a
row built from it would invoke a misspelt id and pass while the image's own call is refused.

**The `TM-28` amendment — `awsds-org-scp-ou-interactive` gains `DenyAgentCoreBuiltInTools`.** Run with
`--phase ou`. Every row is `ro` or `blocked`: no row can open a session, and the runtime it names does not
exist.

| Probe | Expected | Statement it answers |
|---|---|---|
| From `awsds-infra-sandbox-1`: `aws bedrock-agentcore get-code-interpreter-session --code-interpreter-identifier aws.codeinterpreter.v1 --session-id <26 zeros>`, and `get-browser-session` on `aws.browser.v1` | `AccessDenied` naming the Interactive document | `DenyAgentCoreBuiltInTools` on AWS's own tools, through the grant's `*CodeInterpreterSession` and `*BrowserSession`. Authorized, each answered `ResourceNotFoundException`, *"Session not found"* (2026-11-22, before the statement existed) |
| From `awsds-infra-sandbox-1`: `start-code-interpreter-session` and `start-browser-session` naming `awsds_canary_probe-0000000000`, a tool that does not exist | `AccessDenied` | the same statement on a tool of the account's own, which `Resource: "*"` covers |
| The same two starts from `awsds-policy-canary` | `ResourceNotFoundException` (authorized) | none: the contrast, where no Interactive document reaches. It attributes a sandbox refusal that names no policy (the Athena rows' pattern) |
| From `awsds-infra-sandbox-1`: `aws bedrock-agentcore-control get-agent-runtime`, and `aws bedrock-agentcore invoke-agent-runtime`, on a runtime that does not exist | `ResourceNotFoundException` (authorized) | none: the runtime's actions stay open for [Stage 17](../stages/stage-17-sandbox-machine-learning.md) 10.11 |

A deny row reading `ResourceNotFoundException` after the read-back found the document attached means
AgentCore resolved the session or the tool before it authorized: the row is recorded untested (Lesson 21),
and the simulation below reads the statement.

**`InvokeCodeInterpreter`, `ConnectBrowserAutomationStream`, `InvokeWebSearch` and `InvokeWebAnswer` have
no row.** The CLI removes the first, an event stream; the second is a WebSocket; CLI 2.37.12's model
carries neither web call (`SUP-451`). They are read as a Sandbox project role, the Region in the context
(`SUP-008`), on `*`: each must read `explicitDeny` with `AllowedByOrganizations` false.

```bash
aws iam simulate-principal-policy --policy-source-arn <a Sandbox project role's ARN> --action-names bedrock-agentcore:InvokeWebSearch bedrock-agentcore:InvokeWebAnswer bedrock-agentcore:InvokeCodeInterpreter bedrock-agentcore:ConnectBrowserAutomationStream bedrock-agentcore:StartCodeInterpreterSession bedrock-agentcore:StartBrowserSession --context-entries ContextKeyName=aws:RequestedRegion,ContextKeyValues=us-west-2,ContextKeyType=string --query 'EvaluationResults[].[EvalActionName,EvalDecision,OrganizationsDecisionDetail.AllowedByOrganizations]' --output text --profile awsds-infra-sandbox-1
```

## Phase 5 — step 7.8's documents, one attach at a time

**7.8's documents are not all the same kind of thing.** Each is attached alone, measured, and only then is the
next one touched; two of them break in ways the previous phases have no equivalent for.

| Order | Document | Attach to | Measure with | Undo |
|---|---|---|---|---|
| 1 | `awsds-org-scp-tag-enforcement` | root | `--phase tags` | detach |
| 2 | `awsds-org-tag-policy` | root | `./aws/org-policies.py` — no probe exists | detach |
| 3 | `awsds-org-rcp-perimeter` | **`Policy Test` OU first**, root after | `--phase rcp` | detach |
| 4 | `awsds-org-declarative-ec2` | root | `--phase decl` **and** `./aws/declarative-ec2.py` | detach **rolls state back** |

### 1 — the tag-enforcement SCP

In `--phase tags` only the pattern is evidence, read in the canary and in Staging: the two untagged and the
two single-tag rows must read `DENY-SCP`, and the two fully tagged rows must still read `DryRunOperation`
(`SUP-002`).

**A run where every row denies is a failure, not a strict pass.** It is what an over-broad `Resource` element
produces: `aws:RequestTag` does not populate for the subnet, security group or volume that the same
`RunInstances` call references, so `Resource: "*"` denies every launch, tagged or not. The fully tagged row
is the only thing that separates the intended control from that.

### 2 — the tag policy, which has no probe

It carries no `enforced_for`, so it **reports** and prevents nothing: there is no call it refuses, and
nothing for the battery to attempt. It is read, not probed:

```bash
aws organizations describe-effective-policy --policy-type TAG_POLICY --profile awsds-infra-staging --region us-east-1
```

The answer verifies the attach only when it carries the document's tag keys: `{}` is also the answer when
nothing is attached (`SUP-019`). Reading a compliance *report* needs the Resource Groups Tagging API.

### 3 — the RCP, which is staged because the failure mode is a lockout

**Attach it to the `Policy Test` OU first and leave it there until `--phase rcp` is green.** For
`sts:AssumeRoleWithSAML` and `sts:AssumeRoleWithWebIdentity` the caller has **no AWS principal yet**, so
`aws:PrincipalOrgID` cannot populate and a `StringNotEqualsIfExists` form denies **unconditionally**.
**Identity Center *is* the external federation**: every account holds a SAML provider
`AWSSSO_<id>_DO_NOT_DELETE`, and the trust policy of `AWSReservedSSO_*` permits **only**
`sts:AssumeRoleWithSAML` + `sts:TagSession` from it. A document naming those actions makes every
permission-set role in every member account unreachable, by CLI and by browser alike, which the root attach
of 2026-08-14 did (`SUP-012`). `EnforceOrgIdentitiesOnRoleAssumption` is scoped to `sts:AssumeRole` +
`sts:SetContext`, matching AWS's own `CT.STS.PV.1`, whose usage note is the authority on which STS actions
may not appear here.

**Before adding any `sts:` action to an RCP, read the trust policy of the role that action reaches.** A
statement naming an action a *trust policy* depends on is a lockout, and it will not announce itself as one.

Between the two attaches comes the step no script can take: **sign in to `Policy Canary` through the access
portal in a browser, as the infrastructure user**, not as `AWS Control Tower Admin`, who has no assignment
there at all. `Policy Canary` is reached by the infrastructure user's **permanent direct assignment** of
`AWSAdministratorAccess` (`docs/ORGANIZATION.md`; Stage 1b step 3.8), the identity behind the
`awsds-policy-canary` profile. The CLI path and the console path are not the same path (their events differ,
Stage 1b step 8.3), and only the console login exercises the federation half.

If it locks the canary out: **detach from the Management account, which is exempt from RCPs.** That
exemption is why this staging is safe and why the root attach is never the first one: **the recovery path is
the console as `AWS Control Tower Admin` on `Management`**. Verify that identity still signs in *before*
attaching an RCP that touches STS.

**The staging proves something only if the canary's credentials are re-vended between the two attaches**
(the cache rule under *How to read every outcome*): probes run on a session minted before the attach pass
whatever the document does.

The `rcp` phase is **all floor and no deny**, a finding rather than an omission (the block at the top of that
phase in `probes.py`). Producing an out-of-organization principal needs an identity this project does not
have and will not create, so the deny half is Lesson 22: verified by `readback.py` and
`./aws/org-policies.py`, never by attempting.

### 4 — the declarative policy, the only document that changes state

It differs from every other document in `policies/`:

- **It is enforced in the service's control plane, not in authorization.** It names no policy id and emits no
  *"explicit deny"* wording. The attribution is the **exception message**, which is why the document sets a
  custom one; the `decl` phase reports `custom-message` or `AWS-default-msg` so that an `exception_message`
  lost in the upload is visible (`SUP-025`).
- **`--dry-run` measures the wrong layer.** It stops after authorization and returns `DryRunOperation`
  whether or not the policy is attached. The four probes therefore carry **no** `--dry-run` and are
  `creates`, canary-only; each has a one-command undo written beside it in `probes.py`. **If any comes back
  `ALLOWED`, run its undo before doing anything else**: the canary has been left in the state the policy
  exists to prevent.
- **Attaching changes existing settings**, and detaching **rolls each attribute back** to what it was before.
  So "attached" and "in effect" are two facts. `./aws/declarative-ec2.py` reads the second, and it is the
  authoritative check; the probes only show that the account is refused when it tries to change them.

**Whether a root attach reaches the management account is unmeasured** (`SUP-025`). SCPs and RCPs skip
Management by design; AWS documents no such exemption for declarative policies, and control-plane enforcement
is not where that exemption lives. Run `./aws/declarative-ec2.py -` in CloudShell on Management, as
`AWS Control Tower Admin`, and record the answer.

### The canary cleanup after the declarative probes

The existing step empties `Policy Canary` after a battery. Add, and only if the corresponding `decl` row came
back `ALLOWED`:

```bash
aws ec2 enable-image-block-public-access --image-block-public-access-state block-new-sharing --region us-west-2 --profile awsds-policy-canary
```

The other three are in `probes.py` next to their probes: `enable-snapshot-block-public-access`,
`disable-serial-console-access`, and `modify-instance-metadata-defaults --http-tokens required`.

## What this battery does not cover, and where each one goes

- **The Region restriction.** It is not written in 7.5 or 7.6 — it is a Control Tower managed control
  (`CT.MULTISERVICE.PV.1`, decision 6) enabled in **7.7**. Its probe is the battery's `region` phase, a
  pair: `aws ec2 create-key-pair --key-name awsds-canary-probe --dry-run` in `us-east-1` must return
  **`UnauthorizedOperation`** and in `us-west-2` must return **`DryRunOperation`** (`run-instances` would
  resolve its AMI in the denied Region and degrade to `UNTESTED`: `probes.py`). Under a loose
  construction — adding `us-east-1` to the allowed list — the first call would succeed and look like a
  pass.
- **The `datazone` carve-out, in both directions.** DataZone validates its roles before it authorizes
  (`SUP-001`), so `CreateDomain` has no row: phase 2's DataZone probe runs by hand with two throwaway roles,
  and the positive half was the domain's own `CreateDomain` in Data Governance
  ([Stage 6a step 0](../stages/stage-06a-unified-studio.md)). The direction of the risk: `ForAllValues:`
  over a key that does not populate evaluates **true**, so a regression denies *everyone*, `Data` included.
- **The RCP's deny half.** Phase 5 covers 7.8, but the RCP is measured **only on its floor**: an
  out-of-organization principal is an identity this project cannot produce, so the deny is read and never
  attempted (Lesson 22, and the table below).
- **A tag policy's compliance report.** It enforces nothing and refuses no call, so there is nothing to
  probe; `./aws/org-policies.py` reads its keys.
- **The positive half of the `Data` OU's catalog-maintenance carve-out.** Phase 4 says why; Stage 5a step
  3.3 read it unreachable, and open question 19 holds when a crawler runs.
- **`bedrock:InvokeModelWithResponseStream`.** The CLI has no command for it, since it removes every
  event-stream operation, so the Bedrock statements that name it are probed on `InvokeModel` alone.
  The streaming action is the one every Claude Code session calls, and a session's CloudTrail events are
  its reading (6e step 6).
- **AgentCore's calls with no CLI operation**: `InvokeCodeInterpreter`, `ConnectBrowserAutomationStream`,
  `InvokeWebSearch` and `InvokeWebAnswer`, read by the simulation under the `TM-28` amendment.

### The class the battery cannot reach — verified by *reading*, never by attempting

**A green run is silent about these, so they are listed by name** (Lesson 22). Every principal this project
can obtain is an Identity Center role, so any statement whose condition selects a principal of a kind the
harness cannot produce is invisible to a probe **in both directions**: the call is never made, nothing is
recorded, and an absent row reads exactly like a covered one. The discriminator when a new statement is
written: *can the harness produce a principal that satisfies this condition?* If not, the verification is a
document read, and the plan states the string that proves it.

| Statement | Why no probe reaches it | What to read instead |
|---|---|---|
| `GRRESTRICTROOTUSER` (Control Tower, per OU) | conditioned on `ArnLike aws:PrincipalArn = arn:*:iam::*:root`; no SSO role ever matches | `organizations describe-policy` on the OU's guardrail — **`aws:AssumedRoot` must appear** in the condition (the `ExemptAssumeRoot` parameter, `SUP-022`). Missing it denies `sts:AssumeRoot` into every account beneath, which is 1a step 6's only member-account recovery |
| positive half of D27's catalog-maintenance carve-out | the role trusts `glue.amazonaws.com` alone and is not assumable interactively, so no harness principal can start a crawler as it | the `ArnNotEquals` value read back against the role's real ARN; a crawler's run is open question 19, not a battery probe |
| positive half of the `aws:PrincipalIsAWSService` guard | needs a service principal, which cannot be assumed | the `BoolIfExists` clause is present and spelled `false` |
| all four statements of `awsds-org-rcp-perimeter` | an RCP denies principals from **outside** the organization; there is no IAM user, no second organization and no external IdP here, so every principal the harness can produce carries the org id that makes the deny *not* fire | `readback.py` (four `Sid`s, correct action counts) and the org id in each `StringNotEqualsIfExists`. An anonymous request is denied for three other reasons and names no policy — it proves nothing (Lesson 20) |

**These are checked mechanically by [`aws/org-policies.py`](../../../aws/org-policies.py)**, which reads
the deployed documents and exits 2 if any of them stops saying what it must. Run it after every attachment,
in the same sitting as the battery. It is a different instrument, not a phase of the battery.

**This is the one place where "0 not measured" in the driver's summary is not the whole answer**: the driver
counts probes that ran, and these were never probes. Re-read this table whenever a policy is amended.

## The canary's permanent limitation

**Once the root set is attached, `Policy Canary` inherits it forever**, so every later candidate is tested
*on top of* the existing ceiling rather than in isolation. That is right for regression, since it is the
real evaluation order, and wrong for answering "does *this policy* deny X": denies compose, so a call that
fails may be failing on the root set. The half that stays clean is *must still succeed*, which composition
can only make stricter. For the deny half, read the CloudTrail `errorMessage`, which names the policy id.

---

*Stage: [1c step 7.3](../stages/stage-01c-preventive-policies.md) · Decision:
[D29](../decisions/D29-policy-canary.md) · Documents:
[`terraform-live/identity/org-policies/`](../../../terraform-live/identity/org-policies/README.md) ·
Outcomes go to the log of the stage whose step ran the battery ([`docs/log/INDEX.md`](../../log/INDEX.md));
the first battery's is
[`docs/log/log-stage-01c-preventive-policies.md`](../../log/log-stage-01c-preventive-policies.md)*
