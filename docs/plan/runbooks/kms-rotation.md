# Runbook — KMS key rotation

| | |
|---|---|
| **Scope** | The customer managed keys this estate creates, whose automatic rotation is off by [Stage 12](../stages/stage-12-observability-finops.md) decision due 5 (2026-12-02), and the two ways to rotate one by hand: a rotation on demand, new key material under the same key (§R), and a replacement, a new key and the old one deleted once nothing needs it (§M). §X deletes a key, §V reads the state, §U lists what no sitting has measured. Written from AWS's documentation and the code; §M1 and §X ran in Stage 12 step 11, and no other procedure here has |
| **Operator** | The **infrastructure user**, permission set **`InfrastructureAccess`**, the `awsds-infra-*` profile of the key's account (`aws/AWS-CLI.md`). Everything but §V is a write, run on the user's authorization |
| **The rules** | A rotation re-encrypts nothing: what a key encrypted stays readable only through that key. A deleted key takes every ciphertext still under it, with no undo after the waiting period. Rotation is a Terraform attribute (`kms-key`'s `enable_key_rotation`, a literal in `production/bootstrap/pki-key.tf`, the one key outside the module), so it is turned on or off in code, never by CLI |

## O. The keys

Each key's alias is `alias/awsds-<env>-<component>`, where `<env>` is `backend.py`'s `ENV_TOKENS`
(`data` for Data Governance, `prod` for Production).

| Key | Account, slice | What it encrypts | §R today |
|---|---|---|---|
| `awsds-<env>-tfstate`, one per account | every account's `bootstrap/` until [Stage 12](../stages/stage-12-observability-finops.md) step 11.3.3 | the state versions written before step 11.3's rewrite, noncurrent since and given up: `PendingDeletion` since 11.3.3's applies on 2026-12-04, deleted 2027-01-03 from 15:46:11 to 15:48:04 UTC | no |
| `awsds-prod-tfstate-pki` | Production, `bootstrap/` (`pki-key.tf`) | `production/pki/`'s state (D36) | yes |
| `awsds-data-data` | Data Governance, `data/` | the lake buckets, Glue's security configuration (crawler logs, bookmarks) | yes |
| `awsds-sandbox-data` | Sandbox, `data/` (`consumer-data`) | the sandbox lake, the warehouse namespace | no |
| `awsds-staging-data`, `awsds-prod-data` | the targets' `data/` (`consumer-data`) | the data buckets, Athena's results, the job and chain log groups; Production's warehouse namespace | no |
| `awsds-<env>-project`, Sandbox, Staging, Production | `sandbox/sagemaker/`, the targets' `studio/` (`sagemaker-prereqs`) | what the blueprints create (`KmsKeyArn`), the projects bucket, the `datazone-*`, `airflow-*` and `/aws/mwaa-serverless*` log groups | yes |
| `awsds-data-project` | Data Governance, `publishing/` (6f's pilot) until 6f's 11.12 | nothing since 6f's 11.12 (Stage 12 step 11.4): `PendingDeletion` since 2026-12-02 22:00:50 UTC, deleted 2027-01-01 22:00:50 UTC | no |
| `awsds-prod-registry` | Production, `registry/` | the ECR repositories, the CodeArtifact domain, the releases bucket; GitLab's two buckets from Stage 12 step 11.2.1 (applied 2026-12-02), and its data volume from 11.2.2 | yes |
| `awsds-prod-gitlab` | Production, `foundation/` until Stage 12 step 11.2.3 | the six GitLab backups of 2026-11-10 to 2026-11-23, which expire by 2026-12-23, and noncurrent versions in its two buckets, given up: `PendingDeletion` since that apply on 2026-12-04 00:21:26 UTC, deleted 2027-01-03 00:21:26 UTC | no |
| `awsds-prod-proxy-log` | Production, `networking/` until Stage 12 step 11.1 | the events of `/awsds/prod/proxy` written before Stage 12 step 11.1: `PendingDeletion` since that apply on 2026-12-02, deleted 2027-01-01 23:31:28 UTC | no |

"§R today" is the key policy's answer. Every key but three delegates `kms:*` to its account, where
`InfrastructureAccess` carries `AdministratorAccess`. The three keys `consumer-data` makes (D31) list their
administration actions, and `kms:RotateKeyOnDemand` is not among them.

Stage 12 decision due 6 removed eight of the seventeen, each `PendingDeletion` by 2026-12-04: the five
state keys, the proxy log's, GitLab's and `awsds-data-project`. Nine remain. The state buckets encrypt
under the AWS managed key `aws/s3`, which AWS rotates and no procedure here touches, and their bucket
policy names the state's readers.

## D. The rotation's state

Stage 12 decision due 5 turns automatic rotation off on every key: `kms-key` `v0.2.0`'s `enable_key_rotation`
defaults to `false`, and `pki-key.tf` sets it on the one bootstrap key. Fourteen keys read `False` since
2026-12-02, and `awsds-staging-data` and `awsds-prod-data` since R3's applies of their slices at 23:44 UTC on
2026-12-03; the nine enabled keys read `False` on 2026-12-04. `awsds-data-project` read `True` until Stage
6f's 11.12 scheduled its deletion on 2026-12-02.

- **The fee.** A key bills 1.00 USD a month, prorated by the hour. Each of its first two rotations,
  automatic or on demand, adds 1.00, and later rotations add nothing, so a key never bills more than 3.00.
  A key pending deletion bills nothing: Cost Explorer, read 2026-12-04, has Production's
  `us-west-2-KMS-Keys` line at 0.2258 USD a day on 2026-12-02 and 0.1935 on 2026-12-03, the day after the
  proxy log's key was scheduled, and Data Governance's at 0.0968 on 2026-12-01 and 0.0645 on 2026-12-03.
- **Turning it back on** is `enable_key_rotation = true` in the key's slice, applied. The next rotation is
  dated from that enable date, every 365 days unless `rotation_period_in_days` says otherwise (90 to
  2560).
- **What is given up with rotation off** is the schedule. §R rotates a key at will.

## Choosing the procedure

| | §R, on demand | §M, a replacement |
|---|---|---|
| What changes | the key material; the key's id, ARN, alias and policy stay | the key: a new id and ARN, and every reference to them |
| Old ciphertexts | readable through the same key, forever | readable only until the old key is deleted, so they are re-encrypted or allowed to expire first |
| The fee | +1.00 a month at the first, +1.00 at the second, then nothing | both keys bill until the old one is scheduled for deletion |
| The work | one call | every consumer of the key, by class (§M1 to §M6) |
| When | a rotation an audit or a policy asks for | a key suspected compromised, or a rotation that must not add to the fee |

## R. A rotation on demand

1. **Resolve the key's id.** The rotation calls take an id or an ARN, never an alias:

   ```bash
   K=$(aws kms describe-key --key-id alias/awsds-prod-registry --profile awsds-infra-prod --query KeyMetadata.KeyId --output text)
   ```

2. **Rotate.** The call starts the rotation at once; the new material reaches every KMS host shortly
   after. It works with automatic rotation off, up to 25 times per key, and changes no automatic
   schedule:

   ```bash
   aws kms rotate-key-on-demand --key-id "$K" --profile awsds-infra-prod
   ```

3. **Read it back** with §V's `list-key-rotations`: a new entry, `RotationType` `ON_DEMAND`.

The three `consumer-data` keys refuse step 2 until the module's `EnableKeyAdministrationInThisAccount`
statement names `kms:RotateKeyOnDemand`: a module version, then the three `data/` slices' applies
(Recipe B of [`terraform-changes.md`](terraform-changes.md)). The call is also refused with
`ConflictException` while an automatic rotation runs or is due within 20 minutes, which rotation off
rules out.

## M. A replacement

The order holds for every class; §M1 to §M6 add what each class's consumers need. Each step is a
Terraform change in the key's slice and the slices that consume it, planned and read before its apply
(Recipe A or B). Stage 12 step 11 replaced the state keys (§M1) and the GitLab key (§M5) and removed the
proxy log key (§M6); the first replacement of each other class is a sitting of its own (§U).

1. **The new key beside the old one**, under a temporary alias, `awsds-<env>-<component>-next`, with the old
   key's policy document. Apply.
2. **Every grant that names the old key's ARN names the new one too**: the key policies of other keys,
   IAM statements, bucket policies, cross-account statements. The consumers are found from the key's
   output: `grep -rn '<the output name>' terraform-live`.
3. **The writers point at the new key**: a bucket's default encryption, a log group's key, a Glue
   security configuration, an Athena workgroup, a blueprint parameter. New data lands under the new key
   from this apply.
4. **What already exists moves**, by class: copied under the new key, or left to expire.
5. **The alias moves to the new key**, and the consumers that resolve the key by alias
   (`data.aws_kms_alias`, the state backend) follow at their next apply. The Terraform shape of this
   switch is unmeasured.
6. **The old key leaves the code** once §X's reading finds nothing using it.

### M1. The state keys

Since Stage 12 step 11.3.1 the backend names a key for `production/pki/` alone, `alias/awsds-prod-tfstate-pki`;
every other state object takes the bucket's default, `aws/s3`, and a replacement concerns D36's key. Step
11.3 ran this section for the five account keys from 2026-12-02 to 2026-12-04, the new key being `aws/s3`.

- Step 4 copies each state object onto itself under the new key, a new version with the same content:
  `aws s3 cp s3://awsds-<env>-tfstate/<key> s3://awsds-<env>-tfstate/<key> --sse aws:kms --sse-kms-key-id <new key ARN>`.
  The bootstrap slice's own state is one of them.
- For `aws/s3`, step 11.3.2 in Staging ran `aws s3api copy-object --bucket <bucket> --key <key>
  --copy-source <bucket>/<key> --copy-source-if-match <its ETag> --server-side-encryption aws:kms
  --metadata-directive COPY` on each object whose `head-object` names the old key: no key id is `aws/s3`,
  and the ETag refuses a copy of a version another writer replaced. It runs after a listing finds no
  `.tflock` object, and after the bootstrap's apply, whose own state write lands under the old key
  (`SUP-494`).
- The noncurrent versions stay under the old key for `state_noncurrent_version_days`, 90 days. The old key
  is deleted after them, or the state's history before the copy is given up. Step 11.3.3 gave it up on
  2026-12-04: a key pending deletion refuses every call, so those versions are unreadable since its apply.

### M2. The data keys

- The lake buckets, the sandbox lake and the targets' buckets: every object is copied onto itself under
  the new key (S3 Batch Operations for the lake). An Iceberg table's paths do not change. A versioned
  bucket keeps its noncurrent versions under the old key until its lifecycle expires them.
- A writer that names the key in its request breaks at step 5 unless step 3 changed it: the drop-box's
  `PutObject` passes `SSEKMSKeyId` (Lesson 28).
- The log groups: the new key associated, the old events under the old key until their retention ends.
- The warehouse namespaces (Sandbox, Production): the path is unmeasured.

### M3. The project keys

`sagemaker-prereqs` passes the key to the blueprints as `KmsKeyArn`. What a project's environments already
created stays under the old key, and how those resources take a new key is unmeasured. `awsds-data-project`
left with Stage 6f's 11.12 instead, `PendingDeletion` since 2026-12-02.

### M4. The registry key

ECR and CodeArtifact take a key only at creation, and neither API changes it. A replacement pulls every
image and pushes it to a repository created under the new key, where the digests do not change, and
publishes every package again into a new domain. A repository keeps its name only once the old one is
deleted; otherwise every reference to its URI changes. The releases bucket's objects are copied as in §M2.
The old key goes after the last repository and the domain under it.

### M5. The GitLab key

- The objects and backup buckets: copied as in §M2. The backups expire in 30 days.
- The data volume takes a key only at creation, and `production/tooling/`'s `aws_ebs_volume` replaces the
  volume on a new `kms_key_id`. The volume moves by [`gitlab.md`](gitlab.md) §B's backup, destroy, re-apply
  and restore, the new `kms_key_id` committed before the re-apply, so the new volume is born under the new
  key. DLM's daily snapshots of the old volume keep the old key, seven at a time.
- Done 2026-12-04 (Stage 12 steps 11.2.2 and 11.2.3, its log): the volume onto the registry key, the seven
  snapshots deleted by hand, and `alias/awsds-prod-gitlab` scheduled for deletion.

### M6. The proxy log key

Stage 12 step 11.1 removed the key on 2026-12-02: the log group back on CloudWatch Logs' own encryption, in
place, and the events written before read only until the key's deletion, given up by decision due 6. A key put back
on the group would take new events alone, as an association does.

## X. Deleting a key

1. **Nothing uses it.** CloudTrail keeps 90 days of KMS calls. No `Decrypt` or `GenerateDataKey` on the old
   key since step 4 other than the copies. The calls are looked up by event name and filtered on the key's
   ARN: a lookup by `ResourceName` returns a key's management events and none of its cryptographic calls
   (`SUP-045`). Each lookup lands in a file first, so a failed call is not read as an empty answer
   (Lesson 46), and its oldest event says how far back the answer reaches; `--max-items` caps it:

   ```bash
   K=<old key ARN>; P=<profile>; D=$(mktemp -d)
   for E in Decrypt GenerateDataKey; do
     aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventName,AttributeValue=$E --profile $P --max-items 12000 --output json > $D/$E.json || echo "lookup $E FAILED"
     jq -r --arg e $E '"\(.Events|length) \($e) events, oldest \(.Events[-1].EventTime)"' $D/$E.json
     jq -r --arg k "$K" '.Events[] | .CloudTrailEvent | fromjson | select([.resources[]?.ARN] | index($k)) | [.eventTime, .eventName, (.userIdentity.sessionContext.sessionIssuer.arn // .userIdentity.arn)] | @tsv' $D/$E.json
   done
   ```

2. **The deletion is scheduled by the apply that removes the key from the code**, with `kms-key`'s
   30-day waiting period. A key pending deletion refuses every call, so what still needs it fails during
   the window, in the open, and its refusal is in CloudTrail.
3. **A refusal in the window is answered by cancelling**: `aws kms cancel-key-deletion`, then
   `aws kms enable-key`, since a cancelled key comes back disabled, then the key imported into its slice's
   state again. The window bills as though the deletion was never scheduled.
4. **After the window** the key and every ciphertext under it are gone.

## V. The readings

Every key of one account, with its rotation and its state:

```bash
P=awsds-infra-prod
for a in $(aws kms list-aliases --profile $P --query "Aliases[?starts_with(AliasName,'alias/awsds-')].AliasName" --output text); do
  k=$(aws kms describe-key --key-id "$a" --profile $P --query KeyMetadata.KeyId --output text)
  printf '%s %s %s\n' "$a" "$(aws kms describe-key --key-id "$k" --profile $P --query KeyMetadata.KeyState --output text)" \
    "$(aws kms get-key-rotation-status --key-id "$k" --profile $P --query '[KeyRotationEnabled,RotationPeriodInDays,NextRotationDate]' --output text)"
done
```

- `get-key-rotation-status`: `KeyRotationEnabled`, and with it on, the period and `NextRotationDate`.
- `list-key-rotations --key-id <id>`: the rotations that ran, each `AUTOMATIC` or `ON_DEMAND`, with its
  date and material id.
- The bill: `us-west-2-KMS-Keys` in Cost Explorer, by account ([`docs/PRICING.md`](../../PRICING.md) §2).
- Whether `aws/s3` exists in an account: `aws kms list-aliases --profile $P --query
  "Aliases[?AliasName=='alias/aws/s3'].TargetKeyId" --output text`, or `list-keys`. A `describe-key` on the
  alias creates the key where it is absent (`SUP-495`).

## U. What is unmeasured

- No key in this estate has rotated, automatically or on demand (`list-key-rotations`, read 2026-12-02);
  the first automatic rotation was due 2027-08-15.
- No deletion of a key has completed: `awsds-prod-proxy-log` and `awsds-data-project` are pending until
  2027-01-01, `awsds-prod-gitlab` and the five state keys until 2027-01-03. §M1's rewrite ran in the five
  accounts (Stage 12 step 11.3.2). The
  Terraform shape of §M's alias switch, the warehouse
  namespaces' path (§M2) and the blueprint resources' path (§M3) are read from the documentation and the
  code only; GitLab's volume swap (§M5) ran on 2026-12-04.
- That a rotation enabled again is dated from the new enable date is AWS's page, not a reading.
