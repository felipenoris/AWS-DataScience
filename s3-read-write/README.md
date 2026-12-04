# `s3-read-write` — the project's S3 storage, from the laptop

A small Python library (boto3 as the only runtime dependency) that lets a data scientist,
**outside SageMaker Unified Studio and from any network**, read, write and list files in the S3
storage of their SMUS project — the same `awsds-sandbox-smus-projects` paths the Studio file
browser shows.

The library uses **credential vending via S3 Access Grants**, the surface SMUS itself provisions
(the user's decision of 2026-08-23, strategy 1-A). No bucket-policy statement, no KMS-policy edit
and no static persona grant on the projects bucket exists or is needed — the laptop borrows
the **project role**, scoped down to the project's prefix, for the lifetime of one vended
session.

## The vending path

```
persona session (SSO, any network)                 Studio session
        │                                                │
        │ s3control GetDataAccess                        │ (same identity, different door)
        ▼                                                ▼
S3 Access Grants instance ──assumes──▶ datazone_usr_role_<project>_<env>   (the project role)
        │                                                │
        │ short-lived credentials,                       │
        │ scoped to the granted prefix                   │
        ▼                                                ▼
   s3://awsds-sandbox-smus-projects/<domain-id>/<project-id>/shared/...
```

- SMUS registers, at project provisioning, an Access Grants **location** covering the
  project's prefix, with the project role as the location's vending role (measured
  2026-08-23).
- A **grant** on that location authorizes the persona role to call `GetDataAccess` for the
  prefix; the vended session *is* the project role, so bucket access and the project CMK
  behave exactly as they do for Studio itself.
- The persona's own permissions carry only the vending handshake — the customer-managed policy
  `awsds-org-project-storage-vending`, referenced by `DataScientistAccess` — which opens no object.

## Prerequisites — administered outside this library

1. **The persona's vending permission applied** — two slices, the object first: the
   customer-managed policy `awsds-org-project-storage-vending` in
   [`sandbox/foundation/`](../terraform-live/sandbox/foundation/persona-vending.tf), one per
   account in `backend.py`'s `PERSONA_VENDING_ACCOUNTS` (Sandbox alone), then the reference to it
   from `DataScientistAccess` in
   [`terraform-live/identity/sso/`](../terraform-live/identity/sso/permission-sets.tf). Applied
   in the other order, the permission set fails to provision until the object exists.
2. **One grant per project** on the SMUS-provisioned location — a write to AWS, authorized per
   occurrence. Recipe (infrastructure user, Sandbox):

   ```bash
   aws s3control list-access-grants-locations \
     --account-id "$(aws sts get-caller-identity --query Account --output text --profile awsds-infra-sandbox-1)" \
     --profile awsds-infra-sandbox-1
   ```

   Take the `AccessGrantsLocationId` whose `LocationScope` is the project's prefix, and the
   persona role ARN from:

   ```bash
   aws iam list-roles --path-prefix /aws-reserved/sso.amazonaws.com/ \
     --query "Roles[?contains(RoleName,'DataScientistAccess')].Arn" --output text \
     --profile awsds-infra-sandbox-1
   ```

   Then create the grant, confined to the project's `shared/` scope — the scope the Tooling
   environment reports as its project-files location (`nonGitProjectRepositoryLocation`),
   while `dev/` is the environment's own working state (its `s3BucketPath` and
   `athenaOutputUri` both point into `dev/` — read from `get-environment`, 2026-08-23) and is
   deliberately not granted:

   ```bash
   aws s3control create-access-grant \
     --account-id "$(aws sts get-caller-identity --query Account --output text --profile awsds-infra-sandbox-1)" \
     --access-grants-location-id <location-id> \
     --access-grants-location-configuration S3SubPrefix='shared/*' \
     --grantee GranteeType=IAM,GranteeIdentifier=<data-scientist-role-arn> \
     --permission READWRITE \
     --profile awsds-infra-sandbox-1
   ```

   The grant is per project (each project has its own location), revocable with
   `delete-access-grant`, and visible with `list-access-grants`; deleting it closes the path
   without touching any policy. `READWRITE` is Access Grants' write level and **includes
   `s3:DeleteObject`** — the service has no put-without-delete level, so the library's
   no-delete promise is its own API surface, never a control.
3. **Under the monitored VPN profile, the proxy variables** in the terminal (`proxy-on`,
   [client runbook](../docs/plan/runbooks/client-vpn-proxy-configuration.md) §4.1): that profile
   sends the laptop's internet, AWS included, through the proxy. From any other network nothing
   is needed, because no permission set carries a network condition
   ([D39](../docs/plan/decisions/D39-access-by-identity.md)).

## First-run probe sequence

Each step distinguishes a different failure, in order:

| # | Command (persona) | Before the policy is applied | After the policy, before the grant | After both |
|---|---|---|---|---|
| 1 | `aws s3control list-caller-access-grants --account-id <sandbox-account-id> --profile awsds-scientist-sandbox` | `AccessDenied` | empty list | the grant's row |
| 2 | `uv run examples/demo.py --profile awsds-scientist-sandbox` | fails at discovery | fails: "No grants found" | full read/write/list cycle |

The demo prints the vended identity,
`assumed-role/datazone_usr_role_<project>_<env>/access-grants-<uuid>` (measured 2026-08-23, with the
write/list/read-back cycle passing): SSE-KMS under the project CMK works through a vended,
scope-reduced session, with nothing granted to the persona on either the bucket or the key.

## Usage

```python
import boto3
from s3_read_write import s3, vending

persona = boto3.Session(profile_name="awsds-scientist-sandbox")

# Which prefixes can I reach? (no ids needed up front)
grants = vending.list_caller_grants(persona)
target = grants[0]["grant_scope"]  # fine with one grant; read the caveat below

# Trade the persona session for a prefix-scoped project-role session.
project = vending.scoped_session(persona, target)

bucket, prefix = s3.split_s3_uri(target)
s3.list_objects(project, bucket, prefix)
s3.write_object_bytes(project, b"hello", bucket, f"{prefix}hello.txt")
s3.read_object_bytes(project, bucket, f"{prefix}hello.txt")
s3.upload_file(project, "local.csv", bucket, f"{prefix}local.csv")
s3.download_file(project, bucket, f"{prefix}local.csv", "roundtrip.csv")
```

**`grants[0]` is not a safe default.** Discovery returns more than one grant for a data scientist in
Sandbox — the per-group *sandbox lake* prefix (`s3://awsds-sandbox-lake/<sso-group>/*`, Stage 16) is
listed beside the project-storage one, and the two vend **different identities** (the lake's
dedicated access role versus the project role) into different buckets under different rules. Taking
the first element picks whichever the service happens to list first: measured 2026-08-26, the lake
grant came first, so code written when one grant existed would start writing to a different bucket
with no line changed. **Pick the target by matching `grant_scope`**, never by position;
`examples/demo.py --target` is the same rule on the command line.

Conventions follow the reference project [`benes3`](https://github.com/felipenoris/benes3):
every public function takes a pre-authenticated `boto3.Session` as its first parameter —
authentication lives in `vending`, object operations in `s3`, and the seam between them is a
plain session object. There is **no delete function** (an API-surface choice, not a control;
see the recipe note above) and no automatic credential renewal (vend again when the session
expires).

## Limits

- **Vended credentials are bearer tokens** for their lifetime (default 3600 s, min 900): once
  issued they work wherever they are presented, the same accepted shape as the remote-IDE
  sessions (open question 14). Prefer short durations.
- **One object per account the permission set reaches** (prerequisite 1). The policy names its
  **own** account's Access Grants instance, read from the caller, so nothing in it is
  Sandbox-specific; before an account's first project creates the instance, the policy matches
  nothing there (an IAM policy may name a resource that does not exist).
- **One grant = one project × one persona role.** The grain is the persona role (every data
  scientist), this estate's declared entitlement grain — per-user attribution was declined by
  design (`docs/GOVERNANCE.md`, "the grain rule"). Access Grants never consults SMUS project
  **membership**, so once a project holds a grant, every `DataScientistAccess` holder can reach
  that project's `shared/*` from a laptop, member or not — coarser than Studio's own membership
  gate. That is part of the 2026-08-23 decision, not a consequence of the Stage 5a grain rule,
  which was argued over the lake surfaces.

## Development

Independent `uv` project (Python 3.14, like the rest of the repository):

```bash
cd s3-read-write && uv sync && uv run python -c "import s3_read_write"
```
