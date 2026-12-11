# Log — Stage 6h — The Redshift connection in SageMaker Unified Studio

*The stage file is [`docs/plan/stages/stage-06h-redshift-connection.md`](../plan/stages/stage-06h-redshift-connection.md).
Every entry names whose hand wrote it. `[Claude]` is a reading or an authored change; `[Claude⚡]` is
an apply; `[user]` is something done by hand, with any measurement pasted verbatim.*

*Identifiers are redacted as [`INDEX.md`](INDEX.md) requires: an account id becomes the account's name
in angle brackets, an e-mail address inside an ARN becomes that user's role. Everything else in a pasted
output stays verbatim. All times UTC.*

---

## 2026-09-20 — layer 3 exists, layers 1 and 2 are code with nobody in them, and the portal half is owed

*Written by Claude in the sitting that ran it, at the user's instruction to execute the stage and log
each step. Every reading is Claude's own, from `awsds-infra-sandbox-1` (account `Sandbox Account 1`,
permission set `InfrastructureAccess`). The stage's pass 2 and most of step 5 are the user's, in the
portal and from a space, and are not done.*

### 0.1 — the project's identifiers

One project exists in Sandbox, created 2026-08-22 at [Stage 6a](../plan/stages/stage-06a-unified-studio.md)
pass 3. Its two service-minted names, read from the API:

| What | Value |
|---|---|
| project role | `datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c` |
| the project's own security group | `datazone-avhvbqn37ty7m8-dev` (`sg-0fee1c059b82e3562`) |
| project id | `avhvbqn37ty7m8` — the first segment of both names |

`sandbox/warehouse/`'s `projects` map takes exactly these two names per entry and **validates that the
project segment of each equals the map key**, because a mismatch would put one project's role under
another's tag — the two halves of layer 1 and layer 2 pointing at different projects, which is the
whole failure one map exists to prevent.

### The finding that changes the stage: layer 1 admits ONE project

AWS, *Gaining access to Amazon Redshift resources*, read 2026-09-20: the admin **"adds 1 of the
following tags to the Amazon Redshift cluster or workgroup and its namespace"** — either
`AmazonDataZoneProject={{projectID}}`, *"to allow only a specific … project to access it"*, or
`for-use-with-all-datazone-projects=true`, *"to allow all Amazon SageMaker Unified Studio projects in
this account to access it"*.

**There is no per-project list, because `AmazonDataZoneProject` is a tag key and a key holds one
value** — on the workgroup and on the namespace alike. So this stage's own step 2.1, *"one tag per
admitted project"*, is not expressible, and the requirement that **one sandbox schema may be shared by
several projects** meets that wall at the second project rather than the first.

**What is not affected**: layer 2 is one IAM policy per project role, and layer 3 is a database role
per schema granted per project. Both are genuinely per project and many-to-many. **Only the
compute-admission gate is single-valued.**

`sandbox/warehouse/`'s `projects` variable therefore refuses a second entry, at plan time, with the
reason in the error message. The alternative it prevents is unreadable: a second entry would silently
overwrite the first project's tag, the first project's connection would stop working, and nothing in
the plan output would say which project lost its access. **A new decision is owed** — 6h decision 8,
below.

### 0.2 — the project role and the D13 boundary

`get-role` per role, never `list-roles` (which omits `PermissionsBoundary` by documented contract).
`datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c` carries `awsds-sandbox-project-boundary`, so INT-15
holds. **Whether that boundary admits `redshift-serverless:` at all is not yet measured** — the
attachment's own precondition checks that the boundary is *present*, which is a different question
from whether it *admits* the action, and the answer arrives when a query is attempted from the project
(the stage's pass 2). If it has to be amended, `terraform-modules/sagemaker-prereqs/boundary.tf` is the
single source and the amendment is a module version bump under Recipe B.

### 0.3 — the credential type, and the reason the decision is not taken here

The stage's callout was confirmed against the page: AWS's **same-account** procedure names only one
credential path — *"The admin then must send you a username and password for a database user that has
access to the compute resources."* The `RedshiftDbUser={{Username}}` tag and the IAM-credentials path
appear **only under the cross-account heading**, on an **access role** a same-account connection does
not have. The two pages do not meet.

**One half of the question did get an answer, and it was not on the page.** `pg_user` on this namespace
already carries **`IAMR:AWSReservedSSO_InfrastructureAccess_<suffix>`**, with **`usesuper = true`** —
an IAM-derived database user nobody created. So the spelling for a role-derived user in this account is
**`IAMR:<role name>`**, which is what 1.4's `CREATE USER` will use for the project role, and the fact
that the admin role's derived user is a **superuser** is worth carrying on its own: an
`InfrastructureAccess` session that reaches the database by IAM is a superuser session, and what bounds
it is the SSO policy rather than anything inside Redshift.

**The decision stays open** because it is the portal that answers it: which of the three types the form
actually offers for a same-account compute is a reading nobody here can take without a portal session.
Both preparations are in place either way — layer 2 grants `GetCredentials`, and a purpose-made secret
is one object to create if the form insists on a password.

### 0.4 — unread

Whether anything at the domain level stops a project member creating a connection of their own. It
needs the portal, and [6f](../plan/stages/stage-06f-data-governance.md) step 1's answer for
`ADD_TO_PROJECT_MEMBER_POOL` (open to every user) is the reason the question matters: if any member may
add a compute connection, layer 1's tag is the only thing between a member and this warehouse.

### 1.1-1.5 — layer 3, in SQL, and two shapes the plan had wrong

**The Data API is the session, and it needs no network path.** Measured from a laptop outside every
VPC: `redshift-data execute-statement` with `--workgroup-name` and the namespace's admin secret runs
SQL on this warehouse with nothing but an IAM identity. So every step below ran without a space, a
connection or a VPN, and that is also why `identity/sso` now denies the whole `redshift-data:` family
to `DataScientistAccess` ([5b](../plan/stages/stage-05b-redshift-serverless.md) 2.3).

| Step | Statement | Result |
|---|---|---|
| 1.1 | `CREATE DATABASE sandbox` | the class container |
| 1.2 | `REVOKE CREATE ON SCHEMA public FROM PUBLIC` + `REVOKE ALL ON DATABASE sandbox FROM PUBLIC` | `public`'s ACL went `=UC/rdsdb` → `=U/rdsdb` |
| 1.3 | `CREATE USER sbx_lab_owner PASSWORD DISABLE NOCREATEDB NOCREATEUSER`, then `CREATE SCHEMA lab AUTHORIZATION sbx_lab_owner QUOTA 1 TB` | the first themed schema |
| 1.5 | `CREATE ROLE sbx_lab_rw` + `GRANT USAGE, CREATE ON SCHEMA lab TO ROLE sbx_lab_rw` | the access role, holding nobody |

**`AUTHORIZATION` takes a USER, not a role.** The first attempt was
`CREATE SCHEMA lab AUTHORIZATION sbx_lab_owner QUOTA 1 TB` with `sbx_lab_owner` created as a **role**,
and Redshift answered `ERROR: user "sbx_lab_owner" does not exist`. Redshift roles cannot own a schema.
So the owner is a **non-login database user** created for the purpose — still not a person and not a
project — and the grants stay on a role, which is what keeps the relation many-to-many. The stage's
1.3 said *"a non-login role this stage creates for the purpose"*; the word was wrong and the intent was
right.

**A schema quota has a floor, and neither bound is on the QUOTA page.**
`ERROR: Schema quota must be between 2048 and 524288000 MB` — so **2 GB minimum, 500 TB maximum**, and
a quota below 2 GB cannot be written at all.

**The name `lab` is this stage's exercise schema, not a business theme.** The requirement is that a
schema is named after the data it will hold; nothing holds data yet, so naming a theme would be
inventing a business fact. The first real theme is the user's to name, and
[`runbooks/redshift-connection.md`](../plan/runbooks/redshift-connection.md) §S is the procedure.

**1.6 — the register rows are in [`docs/AWS_STATE.md`](../AWS_STATE.md)**, in the Redshift grant
register that until today had none. Two rows for `lab`, plus the two database users nobody created.

### The quota refuses at commit, and this is its first exercise anywhere in this estate

Part of 5.2a, done without the project because it needed only a throwaway schema. `quotatest` at the
**2 GB floor**, filled with incompressible rows (1 KB of concatenated `md5(random())` per row,
`ENCODE RAW`, doubled repeatedly):

```
ERROR: Transaction 6250 is aborted due to exceeding the disk space quota in schema(s):
(Schema: quotatest, Quota: 2048, Current Disk Usage: 2458).
Free up disk space or request increased quota for the schema(s).
```

**Three readings in that one message.** The refusal is **at commit**, as documented. The usage
**exceeded the quota inside the transaction before the abort** — 2458 against 2048 — so the quota is
not a hard write barrier, it is a commit-time check. And **1,024,000 rows of 1 KB read as 2458 MB**, so
a quota bounds **disk blocks, not logical bytes**: a 1 TB quota holds rather less than a terabyte of
source data.

An earlier attempt with compressible content (`repeat('x',1000)`) reached **4.2 million rows without
breaching anything** — Redshift's compression defeated it entirely. Worth recording because it is the
shape of a quota test that reports success and proves nothing.

The throwaway schema was dropped. **What is still owed on 5.2a is the half that needs the project**:
that `ALTER SCHEMA … QUOTA` fails for a non-superuser. It is documented as superuser-only and was not
attempted, because the only non-superuser database user here is the schema owner and no credential for
it exists.

### 2.1-2.3 — the gate layers are code, and admit nobody

`sandbox/warehouse/` carries the `projects` map, and it is **empty**. That is deliberate and it is what
makes the stage's verification (vi) answerable at all: the *before* is a measurement rather than an
assumption. With the map empty, `./aws/warehouse.py` reads —

- no `AmazonDataZoneProject` tag on the workgroup or the namespace, and no
  `for-use-with-all-datazone-projects` on either;
- no IAM policy attached to the project role;
- **no ingress rule at all** on the warehouse's security group, so nothing in the VPC can open a
  connection on `5439`.

**Filling it in is one edit and one apply**, and the procedure is
[`runbooks/redshift-connection.md`](../plan/runbooks/redshift-connection.md) §P. It was **not** done in
this sitting, for one reason: step 3.2's connection is the user's act in the portal, and wiring the
gates without it would leave the estate with a project admitted to a warehouse it cannot reach, which
is the state hardest to read later.

### What this stage still owes, and to whom

| Step | What | Why it is not done |
|---|---|---|
| 2.1-2.3 | the project in the map, applied | ordered after the portal decision, so the before/after stays readable |
| 3.1, 3.2 | the connection, and every field the portal asks for | **the portal**, and decision 1 wants the portal path measured once |
| 3.3, 3.4 | the first write from JupyterLab, and the same query from the Data page | **a space**, and the two doors are read apart on purpose |
| 3.5, 3.6 | CloudTrail attribution, and the audit groups for that session | after 3.3; the audit half also waits on the export question 5b 6.1 left open |
| 5.1 | a project outside the map cannot use the compute | needs a second project |
| 5.2, 5.2a, 5.2b | the schema negatives, the quota from inside the project, two projects on one schema | need the project's own session |
| 5.3 | the project cannot administer the warehouse | the policy grants none of it, but that is an omission and not a measurement |
| 5.4 | the persona cannot mint a database session | needs the `awsds-scientist` SSO session |
| 6.4 | keep or drop `lab` | the user's, and it has no hourly meter |
| 6.2 | `WH-9`, `WH-10`, `WH-11` in `./aws/warehouse.py` | **nothing to read until a connection exists.** `WH-7` already compares the tag pair against the authored map on both objects, which is `WH-10`'s substance; `WH-11`'s — the project role's policy and its D13 boundary — is enforced at plan time by the attachment's own precondition in `sandbox/warehouse/iam.tf`, and the runtime form is worth adding when there is a project to read it for. `WH-12` is written and green. Writing checks now that can only report *"no project admitted"* would add three rows that say what `WH-7` already says |

### Decisions

| # | State |
|---|---|
| 1 | **open** — portal or Terraform for the connection. The recommendation stands: the portal first, then the Terraform shape written against the object it produced |
| 2 | **open, and better informed** — the credential type. IAM credentials remain the recommendation, the same-account procedure still names only a username and password, and the `IAMR:<role>` spelling is now measured rather than assumed |
| 3 | **taken: `lineageSync` off.** It is a scheduled query on the estate's most expensive meter and nothing has asked for the lineage nodes |
| 4 | **taken: it stands.** The persona gets the read side and no credential path, and 5b 2.3 applied exactly that — plus the Data API family, which the stage had not thought to deny |
| 5, 6, 7 | answered by the brief, as the stage file records. 7's compensating control is applied: the `DataStorage` alarm, threshold argued in USD |
| **8 — new** | **How a second project is admitted.** Layer 1's tag is single-valued (above), so the options are: **(a)** the wide `for-use-with-all-datazone-projects=true`, accepting that the compute gate becomes per-account and leaning on layers 2 and 3, which are per project and resource-scoped; **(b)** a second workgroup per project on the same namespace — but the **namespace** tag is single-valued too, so this probably does not work and would need measuring first; **(c)** one project per warehouse, which multiplies the `[E]` object rather than the data. **Recommended: (a), with the argument written down** — a project whose role lacks `GetCredentials` still cannot connect, so the wide tag widens a gate that has two narrower gates behind it. It is not taken now because no second project exists, and taking it early would be deciding the shape before the requirement has a shape |

---

## 2026-09-21 — the project is admitted: layers 1, 2, 3 and the door are all applied, and the portal is the only half left

*Written by Claude in the sitting that ran it. The user was in the portal, had raised the sandbox, and
asked whether the absent Redshift connection was expected — it was, and the answer names which layer's
absence produces that exact symptom. Every reading and every apply is Claude's own, from
`awsds-infra-sandbox-1` (account `Sandbox Account 1`, permission set `InfrastructureAccess`).*

### The question that started the sitting, and the layer it points at

The user opened project `eighth-experimentation` and saw no Redshift connection. The runbook's own table
([§O](../plan/runbooks/redshift-connection.md)) predicts that symptom for one layer and not the others:
**layer 1 absent = "the compute does not appear in the project's dropdown at all"**. Layer 2 absent would
have let the connection be created and failed every query at authentication; layer 3 absent would have
shown the cluster with an invisible schema. So the reading was not ambiguous, and the pending half was
Claude's rather than the user's.

### 0.1 re-read — the identifiers have not moved

| What | Value |
|---|---|
| domain | `dzd-d8yrvx1ko7im6o` (`awsds-studio`, `AVAILABLE`) |
| project | `avhvbqn37ty7m8`, `eighth-experimentation`, `ACTIVE` |
| project role | `datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c` |
| the project's security group | `datazone-avhvbqn37ty7m8-dev` (`sg-0fee1c059b82e3562`) |
| its VPC | `vpc-00dca74a35159b11c` |

**The workgroup's two subnets are in that same VPC** (`subnet-016b5a3a62c739894` in `us-west-2b`,
`subnet-09d3399d6b0fec93a` in `us-west-2a`), which is the precondition AWS names for JupyterLab's query
path. The Data page needs no such thing, and step 3.3/3.4 read the two doors apart for that reason.

### Two ceilings read before granting anything, because a grant above a ceiling is inert

Lesson 28's intersection, and Lesson 56's inert line. Layer 2 grants `GetCredentials` to a role that
carries the D13 permissions boundary, so the grant means nothing unless the boundary permits it:

- **the boundary** `awsds-sandbox-project-boundary` (v2) — nine statements, `Allow *` at
  `CeilingIsEverythingTheIdentityPolicyGrants`, and the eight Denies are SageMaker job shapes, direct S3
  on Lake-Formation-registered prefixes, and the lake data key off `kms:ViaService`. **Nothing names
  `redshift-serverless:` or `redshift-data:`**, so the boundary does not narrow layer 2.
- **the SCP** — `awsds-org-scp-baseline` carries exactly two Redshift statements,
  `DenyRedshiftProvisionedClusters` and `DenyRedshiftCostGuardTamperingExceptInfrastructure`. Neither
  touches `GetCredentials` or the Data API family.

### 1.4, 1.5 — the project's database user exists, and holds one role

Order (a) of the stage's chicken-and-egg: create the user, then grant, then let the connection use it.
Through the Data API, on database `sandbox`:

```sql
CREATE USER "IAMR:datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c" PASSWORD DISABLE NOCREATEDB NOCREATEUSER;
GRANT ROLE sbx_lab_rw TO "IAMR:datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c";
```

Both `FINISHED`, 340 ms and 195 ms. Read back:

| `pg_user` | super | createdb |
|---|---|---|
| `IAMR:AWSReservedSSO_InfrastructureAccess_<suffix>` | true | true |
| `IAMR:datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c` | **false** | **false** |
| `dbadmin` | true | true |
| `rdsdb` | true | true |
| `sbx_lab_owner` | false | false |

`svv_user_grants` holds one row: that user, `sbx_lab_rw`, **`admin_option = false`** — so the project
cannot re-grant the role to anyone.

**`IAMR:<role>` is still a prediction, not a measurement.** It is the spelling the documented family uses
and the one this warehouse already carries for the SSO role, but whether a same-account serverless
`GetCredentials` resolves to it is what 3.2 answers. If it is wrong, the symptom is a second,
auto-created user appearing beside this one at the first connection, and the correction is one
`DROP USER` — which is why order (a) was taken.

### What `PUBLIC` already holds, read rather than assumed

The stage carried an owed `REVOKE` on `public` in each database (`db_name` adds a database, it does not
replace `dev`). Read on all three: `nspacl` is `rdsdb=UCDA/rdsdb | =U/rdsdb`, so **`PUBLIC` has `USAGE`
and not `CREATE`** in `sandbox`, `warehouse` and `dev` alike. Nothing owed. `lab` carries no legacy ACL
entry at all — its grants are RBAC, on `sbx_lab_rw`, which is `CREATE` + `USAGE` and nothing else.

### 2.1, 2.2, 2.3 — the map, applied, and a description EC2 refuses

One entry in `sandbox/warehouse/`'s `projects`, and the plan was exactly the four objects the design
promises from one map: `3 to add, 1 to change, 0 to destroy`.

| Object | Layer |
|---|---|
| `aws_redshiftserverless_namespace.this` (update) | 1, the namespace half |
| `aws_iam_policy.project_warehouse["avhvbqn37ty7m8"]` + its attachment | 2 |
| `aws_vpc_security_group_ingress_rule.project_5439["avhvbqn37ty7m8"]` | the door |

**The apply half-failed on the rule's description, and the wording is the finding:**

```
Error: creating VPC Security Group Rule
operation error EC2: AuthorizeSecurityGroupIngress, StatusCode: 400,
InvalidParameterValue: Invalid rule description. Valid descriptions are
strings less than 256 characters from the following set:  a-zA-Z0-9. _-:/()#,@[]+=&;{}!$*
```

The description read `... app ENIs -> Redshift 5439 ...`. **`>` is not in that set** — `=` is, `+` is,
`$` is, the arrow is not. This is the same trap as [5b](log-stage-05b-redshift-serverless.md)'s security
group *description*, which was refused for an apostrophe, and both times the apply was the only
validator: `terraform validate`, `fmt` and `tflint` all pass. Reworded to `app ENIs to Redshift 5439`,
re-applied, and the slice re-plans **`No changes`**.

The workgroup's half of layer 1 is written by `sandbox/warehouse-compute/` from this slice's state:
`0 to add, 1 to change, 0 to destroy`, the tag only, and it too re-plans `No changes`. Both objects read
back `AmazonDataZoneProject=avhvbqn37ty7m8`, and `for-use-with-all-datazone-projects` is **absent on
both**.

**The layer 2 policy, as applied** — two statements, and the workgroup id is a wildcard because the id
does not survive a destroy/re-create while the ARN carries it:

| Sid | Actions | Resource |
|---|---|---|
| `MintADatabaseSessionOnThisAccountsWarehouse` | `GetCredentials`, `GetWorkgroup`, `ListTagsForResource` | `…:workgroup/*` |
| `ListingWorkgroupsHasNoResource` | `ListWorkgroups`, `ListNamespaces` | `*` |

**The `redshift-data:` family is deliberately absent**, per 2.2's "only if 0.3's answer needs it". So the
JDBC path over 5439 is open and the Data API path is not granted to the project. Whether the portal's
Data page needs it is unmeasured, and 3.4's refusal — if it comes — is the measurement that decides it.
Starting narrow is what makes that refusal informative.

### 6.2 — `WH-11` is written, because there is now a project to read it for

The previous entry deferred `WH-11` on the grounds that a check reporting *"no project admitted"* says
nothing `WH-7` does not. That changed with the apply, so `./aws/warehouse.py` gained it: per admitted
project, the role exists, the slice's policy is attached to it, **and the role still carries
`awsds-sandbox-project-boundary`**. The plan-time precondition in `iam.tf` covers the boundary at author
time; this covers it afterwards, when somebody recreates the role. With no project admitted it is a
`note` that says nothing is verified, and outside Sandbox a `note` that D26 admits no project at all.

**`WH-7` failed first, and the defect was the instrument's.** It read `authored none, live
['avhvbqn37ty7m8']` against a map that was plainly there. Two faults in the parser, both Lesson 30 — a
tool's failure reported as a property of the world:

1. it required the map key to be **quoted**, and an identifier-shaped HCL key is written bare;
2. its regex ended the `default` block on a `}` at column zero, so the body ran on through the
   variable's `validation` blocks — and it read an entry called **`roject`**, out of the middle of
   `AmazonDataZoneProject` in an error message.

Both replaced by matching the map's braces. Tested against four inputs — the real file, an empty
`default = {}` (which must still parse, as `{}`, so the check keeps comparing instead of going quiet),
a quoted key, and a missing file.

### The instrument after the sitting

`./aws/warehouse.py awsds-infra-sandbox-1 --sql`, exit 0, **13 pass and 1 note**:

| Check | Reading |
|---|---|
| `WH-7` | `['avhvbqn37ty7m8']`, on both objects |
| `WH-11` | the warehouse policy is attached and the role is still under `awsds-sandbox-project-boundary` |
| `WH-12` | 1 themed schema, 1 role grant, **1 user-role grant** — the first time this is not zero |
| `WH-15` | idle: 9 RPU-seconds in the interval ending 2026-09-21T00:00:00-03:00 |
| `WH-13` | the permanent note: `svv_schema_quota_state` is refused to a superuser |

### What this stage still owes, and to whom

| Step | What | Why it is not done |
|---|---|---|
| 3.1, 3.2 | the connection, and every field the portal asks for | **the portal**, by a project member. Decision 1 wants the portal path measured once, and decision 2's `IAMR:` spelling is confirmed or refuted here |
| 3.3, 3.4 | the first write from JupyterLab, then the same query from the Data page | **a space.** 3.4 is also the measurement that decides whether the `redshift-data:` family joins layer 2 |
| 3.5, 3.6 | CloudTrail attribution, and the audit groups for that session | after 3.3; the audit half still waits on the export question 5b 6.1 left open |
| 5.1 | a project outside the map cannot use the compute | needs a second project |
| 5.2, 5.2a, 5.2b | the schema negatives, the quota from inside the project, two projects on one schema | need the project's own session |
| 5.3 | the project cannot administer the warehouse | the policy grants none of it, and an omission is not a measurement |
| 5.4 | the persona cannot mint a database session | needs the `awsds-scientist` SSO session |
| 6.2 | `WH-9`, `WH-10` | `WH-9` reads a connection that does not exist yet; `WH-10`'s substance is `WH-7` |
| 6.4 | keep or drop `lab` | the user's, and it has no hourly meter |
| — | `max_query_execution_time` binding a non-superuser | the project's database user now exists, so this is testable for the first time — from the project's session, not this one |

### Decisions

| # | State |
|---|---|
| 1, 2 | **open**, unchanged: both are answered by the portal act in 3.2 |
| 3, 4 | taken, as the previous entry records |
| 5, 6, 7 | answered by the brief |
| 8 | **open, and not yet forced.** One project is admitted and the single-valued tag has cost nothing yet. It bites at the second project |

---

## 2026-09-21 — the portal demands an access role on a same-account connection, which AWS's own procedure says it does not

*Written by Claude at the end of the sitting. The three portal readings are the **user's**, from the
data-scientist persona in the project, and are quoted as they were reported. Every documentation reading
and the Terraform are Claude's. **Nothing in this entry is applied**: the access role is authored and
`terraform validate` passes, and no plan has run against it — the SSO session expired twice during the
sitting and the apply is owed.*

### What the user found at the form

Three readings, in the order they arrived:

| Reading | Consequence |
|---|---|
| the **Redshift compute** dropdown offered `awsds-sandbox-warehouse…/dev` | **layer 1 works** — the tag put the compute in the project's dropdown. But the database offered is `dev`, and `lab` is in `sandbox` |
| no `lineageSync` option anywhere in the form | decision 3 costs nothing on this path: the portal cannot turn it on |
| **`Access role ARN` is required; `AWS Secret` is marked optional** | the form refuses to submit without a role AWS's same-account procedure never mentions |

### The contradiction, stated from both sides

AWS's *"Gaining access to Amazon Redshift resources"* splits into two procedures. **Same account** is
three steps: the member sends the project id, the admin adds `AmazonDataZoneProject={{projectID}}` to the
workgroup and its namespace, and *"The admin then must send you a username and password for a database
user that has access to the compute resources."* The access role, its trust policy and the
`RedshiftDbUser` tag appear only under **a different account**. The form's own help repeats it: *"Access
role ARN is optional. Required when connecting to resources in a different AWS account."*

The form then refuses to submit without it, same account, same VPC. So the implemented form and the
documented procedure disagree and the form is what has to be satisfied — Lesson 41's shape, with the
polarity reversed: a vendor **"optional"** that the implementation makes mandatory.

### Why this is the better outcome, and it removes decision 2's fallback

`aws datazone create-connection`'s model settles what "IAM credentials" is.
**`redshiftProperties.credentials` is a tagged union with exactly two variants — `secretArn` and
`usernamePassword`.** There is no IAM variant. So the portal's third option is not a credential type at
all: it is `awsLocation.accessRole` plus the `RedshiftDbUser` tag, which is how a connection reaches a
database with **no standing credential anywhere**.

That is what decision 2 wanted and had no mechanism for. Since the secret is optional and the role is
not, the purpose-made Secrets Manager secret decision 2 held in reserve is **not needed**, and no
password enters the estate.

### Three ceilings read, none of which blocks it

- **the D13 boundary** on the project role — nine statements, `Allow *` at the ceiling, eight Denies over
  SageMaker job shapes, direct S3 on LF-registered prefixes and the lake key. Nothing names `sts:`,
  `redshift-serverless:` or `redshift-data:`.
- **the RCP** — `EnforceOrgIdentitiesOnRoleAssumption` denies `sts:AssumeRole` only where
  `aws:PrincipalOrgID` is not this organization's. The project role is inside it.
- **the tag policy** — constrains `environment`, `project`, `managedby`, `owner`, `costcenter`.
  `RedshiftDbUser` is unconstrained.

### The API is closed to the infrastructure identity

`datazone list-connections` as `awsds-infra-sandbox-1`:

```
An error occurred (AccessDeniedException) when calling the ListConnections operation:
User is not permitted to perform operation: ListConnections
```

That is **DataZone's own authorization layer, not IAM** — the infrastructure identity is not a project
member. `create-connection` was not attempted: the call was **refused by this session's own tooling
guard**, so whether `CreateConnection` lands in the same place is **inferred and not measured**, and the
inference is recorded as one. The consequence stands either way: the connection is created by a project
member in the portal, which is where decision 1 put it.

### The access role, as authored

One per admitted project, from the same `projects` map, so layer 1, layer 2, the door and this cannot
drift apart.

| Piece | Content |
|---|---|
| trust policy | AWS's three statements whole: `sts:AssumeRole` with `sts:ExternalId` = the project id, `sts:SetSourceIdentity` matching `${aws:PrincipalTag/datazone:userId}`, `sts:TagSession` with **both** `AmazonDataZoneProject` and `AmazonDataZoneDomain` pinned |
| permissions | the **same** layer 2 policy document, two holders: the project role for a direct IAM session from JupyterLab, the access role for the portal's connection |
| plus | `tag:GetResources`, `tag:GetTagKeys` — AWS names them for "signing in using IAM credentials", where the user comes from a tag, so the signing identity must read its own tags |
| tag | `RedshiftDbUser = datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c` |

`sts:AssumeRole` on that one role was added to layer 2's policy. AWS publishes the access role's trust
policy and never mentions granting the project role anything, which implies a managed policy already
carries it — a claim about an AWS document's contents, and AWS edits those (Lesson 49). A grant that
works because somebody else's document happens to include it is a grant with no owner.

**The tag's value is chosen to delete a guess.** No page read on 2026-09-21 says whether
`RedshiftDbUser` is used verbatim or prefixed the way an IAM-derived user is spelled. With the project
role's name as the value, the two candidate spellings collapse onto the pair layer 3 needed anyway —
`datazone_usr_role_<project>_<env>` and `IAMR:datazone_usr_role_<project>_<env>`, the second of which
already exists and already holds `sbx_lab_rw`. Creating the first as well means the first connection
cannot land on a user with no privileges; which one the service picked is then a readable fact in
`pg_user` and the other is one `DROP USER`.

**`RedshiftDbRoles` is deliberately absent.** It would map a database role at first sign-in and save the
`GRANT`, but AWS: *"In a case where you pass a role name that doesn't exist in the database, it's
ignored"* — a typo would produce a session with no privileges and nothing anywhere saying why. Layer 3
stays in SQL, where `WH-12` reads it back.

### A comment whose reason was wrong

`iam.tf` recorded `sqlworkbench:*` as refused because *"check-iam-wildcards.py rejects it"*. The script's
matcher is `arn:aws:iam::\*:` and its default target is `terraform-live/identity` — it neither scans this
slice nor judges an action. The refusal stands as an unmeasured wildcard; the reason is corrected, and
the corrected comment says that if 3.5's CloudTrail reading shows the portal needs it, it goes on the
**access role** rather than on the project role.

### Owed at the next sitting, in order

1. **Apply** `sandbox/warehouse/` — the access role, its two policies, the two attachments, and layer 2's
   new `sts:AssumeRole` statement. No plan has run.
2. **Create the second database user**, `datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c` (unprefixed),
   and grant it `sbx_lab_rw`.
3. **Hand the user `terraform output project_access_role_arns`** for the form's mandatory field.
4. **The connection, by the user**, with the **database set to `sandbox` and not `dev`** — by a separate
   database field if the form has one, otherwise through the JDBC URL with the `/dev` suffix replaced.
   Cross-database reads work in Redshift; a cross-database **write** does not, and 3.3 writes a table.
5. Then `pg_user`, `WH-12`, and 3.5's CloudTrail reading — which also decides `sqlworkbench:` and whether
   anything called the provisioned-cluster APIs.

### Decisions

| # | State |
|---|---|
| 1 | **answered in substance: the portal.** Not by preference — the API refuses the infrastructure identity, so a project member in the portal is the only path that exists today. The Terraform shape for the second connection is now writable against a measured object rather than against the API reference |
| 2 | **answered: IAM credentials, and the fallback is withdrawn.** The union has no IAM variant, so "IAM credentials" *is* the access role plus `RedshiftDbUser`; and because the secret is optional, no standing credential is needed. The purpose-made secret stays unbuilt |
| 3 | **taken, and now free**: the portal offers no `lineageSync` toggle on this path |
| 4 | taken, as the previous entries record |
| 5, 6, 7 | answered by the brief |
| 8 | open, and not yet forced |

---

## 2026-10-09 — the access role is applied, and the database half waits on the hub

*Written by Claude in the sitting that ran it. The apply is Claude's, from `awsds-infra-sandbox-1`
(account `Sandbox Account 1`, permission set `InfrastructureAccess`). Eighteen days passed since the
previous entry and the estate was found entirely down.*

### State found

`make status`: **burn 0.0000 USD/h**, every `[E]` slice at zero resources, both hub hosts `stopped`, and
**no workgroup**. `iam list-roles` carried only `awsds-sandbox-warehouse-exec`, so the access role
authored on 2026-09-21 had never been applied — which is what that entry said and what this one
confirms rather than assumes.

### The apply

`sandbox/warehouse/` is `[P]`, so it needs no compute and no hub. Plan: **4 to add, 1 to change, 0 to
destroy**, and the change is layer 2's policy gaining its `sts:AssumeRole` statement.

| Object | Action |
|---|---|
| `aws_iam_role.project_access["avhvbqn37ty7m8"]` | create |
| `aws_iam_policy.project_access_tags["avhvbqn37ty7m8"]` | create |
| `aws_iam_role_policy_attachment.project_access_warehouse[…]` | create |
| `aws_iam_role_policy_attachment.project_access_tags[…]` | create |
| `aws_iam_policy.project_warehouse["avhvbqn37ty7m8"]` | update |

Re-plan: **`No changes`**, exit 0. Read back: the role carries `RedshiftDbUser =
datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c` and both policies are attached. The value a project
member needs is now an output:

```
project_access_role_arns = {
  "avhvbqn37ty7m8" = "arn:aws:iam::<Sandbox Account 1>:role/awsds-sandbox-warehouse-access-avhvbqn37ty7m8"
}
```

### Why the database half did not run, and it is a rule rather than a problem

Step 2 of the previous entry's list — the unprefixed database user — needs a **workgroup**: the Data API
serves SQL through the workgroup, and the namespace alone serves none. Raising
`sandbox/warehouse-compute` was refused:

```
awsds-prod-vpn         stopped i-…
awsds-prod-proxy       stopped i-…  <-- this one
```

**A spoke `up` refuses while a hub host is stopped** (D38, 6c step 7.2), and the refusal named the proxy.
The Data API itself needs neither the hub nor the proxy nor `sandbox/egress` — it reaches a private
workgroup from outside every VPC — so the guard is the estate's rule and not a technical dependency
here. It was **not worked around**: `slices.py` is the sanctioned path and a by-hand
`terraform apply` on that slice would have bypassed a guard somebody put there on purpose.

### Owed, and the order has collapsed into one sitting

Everything left needs the environment up, and the user's portal act needs it too, so the database user
belongs in the same sitting rather than ahead of it:

1. `make hub-up`, then `make up ENV=sandbox` — or `--only warehouse-compute` once the hub is up, which is
   enough for the database half alone.
2. **[Claude]** `CREATE USER "datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c" PASSWORD DISABLE
   NOCREATEDB NOCREATEUSER` and `GRANT ROLE sbx_lab_rw` to it — the unprefixed spelling, so that
   whichever form `RedshiftDbUser` resolves to lands on a granted user.
3. **[user]** the connection, credential type **IAM credentials**, the access role ARN above, and the
   database set to **`sandbox`** rather than the dropdown's `dev`.
4. **[Claude]** `pg_user` for which spelling appeared, a `DROP USER` for the other, `WH-12`, and 3.5's
   CloudTrail reading.

---

## 2026-10-10 — both candidate database users exist and both hold the role; the form is unblocked

*Written by Claude in the sitting that ran it. The user raised the sandbox; the two statements and every
reading are Claude's, from `awsds-infra-sandbox-1` (account `Sandbox Account 1`, permission set
`InfrastructureAccess`).*

### State found

`make status ENV=sandbox`: `egress` **27 resources**, `warehouse-compute` **2**, `probes` **4**. The
workgroup reads `AVAILABLE` at base 4 / max 8. The namespace is `[P]`, so `lab`, `sbx_lab_owner`,
`sbx_lab_rw` and the prefixed database user all survived the eighteen-day down period unchanged.

### The second spelling

```sql
CREATE USER "datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c" PASSWORD DISABLE NOCREATEDB NOCREATEUSER;
GRANT ROLE sbx_lab_rw TO "datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c";
```

`FINISHED` at 12,503 ms and 4,575 ms — the first statement is the session's cold start, not the work.

| `pg_user` | super | createdb | `sbx_lab_rw` |
|---|---|---|---|
| `IAMR:AWSReservedSSO_InfrastructureAccess_<suffix>` | true | true | — |
| `IAMR:datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c` | false | false | yes, `admin_option = false` |
| `datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c` | false | false | yes, `admin_option = false` |
| `dbadmin` | true | true | — |
| `rdsdb` | true | true | — |
| `sbx_lab_owner` | false | false | — |

**Both candidate spellings now hold the role**, which is the whole point: the access role's
`RedshiftDbUser` tag carries the project role's name, no page says whether the platform uses that value
verbatim or prefixes it `IAMR:`, and the project's first connection therefore cannot land on a user with
no privileges. One of the two is scaffolding and is removed once `pg_user` says which.

### The instrument

`./aws/warehouse.py awsds-infra-sandbox-1 --sql`, exit 0, **13 pass and 1 note**:

| Check | Reading |
|---|---|
| `WH-11` | the warehouse policy is attached and the role is still under `awsds-sandbox-project-boundary` |
| `WH-12` | 1 themed schema, 1 role grant, **2 user-role grants** |
| `WH-15` | idle: 0 RPU-seconds in the interval ending 2026-10-10T00:00:00-03:00 |
| `WH-7` | `['avhvbqn37ty7m8']`, on both objects |
| `WH-13` | the permanent note |

Every layer Claude owns is applied and read back. What remains is the portal act and what it measures.

---

## 2026-10-10 — the connection exists, and CloudTrail names every caller: three refusals, and the access role is the database identity

*Written by Claude in the sitting that ran it. The connection was created by the **user**, in the portal,
as the data-scientist persona; the quoted portal error is theirs. Every CloudTrail reading, the policy
change and its apply are Claude's, from `awsds-infra-sandbox-1` (account `Sandbox Account 1`, permission
set `InfrastructureAccess`).*

### 3.2 — the connection, and the first attempt's error was an ARN

The user's first two attempts failed with:

```
Unable to assume AccessRole. User: arn:aws:sts::<Sandbox Account 1>:assumed-role/datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c/<session>
is not authorized to perform: sts:AssumeRole on resource:
arn:aws:iam::<Sandbox Account 1>:role/datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c
```

The resource is the **project role itself** — the role trying to assume itself, because the field held the
wrong ARN. With `awsds-sandbox-warehouse-access-avhvbqn37ty7m8` the form accepted, and the compute
registered as **`redshift-serverless.redshift`**, reading **`Available`**.

> **A refused `sts:AssumeRole` records no `roleArn`.** Both denials are in the trail at 03:41:43Z and
> 03:43:15Z with `requestParameters.roleArn` **absent** and no `externalId`, while the two successes
> carry the target in full. So the trail says *denied* and not *denied for what*: the only evidence of
> which role was requested is the portal's own error text. Worth knowing before attributing a refusal
> from the trail alone.

### `Available` is the object's health, not a database session

`pg_user` after the connection was created and read `Available`: **the same six users, unchanged**. No
third spelling appeared, so **creating the connection mints no database session** — which means the
`RedshiftDbUser` question is still open and the `DROP USER` still owed. A database user is created when
credentials are *used*, not when they are minted.

### 3.5 — the attribution, from the account's own trail

Three hours, by event source, after the connection existed:

| Call | Result | Caller |
|---|---|---|
| `sts:AssumeRole` → the access role | ok ×2 | the **project role** |
| `sts:AssumeRole` → (target not logged) | **AccessDenied** ×2 | the project role — the wrong-ARN attempts |
| `redshift-serverless:ListWorkgroups` | ok ×1 | the **project role** |
| `redshift-serverless:GetWorkgroup` | ok ×3 | the **access role** |
| `redshift-serverless:GetCredentials` | ok ×2 | the **access role** |
| `redshift-serverless:GetNamespace` | **AccessDenied** ×1 | the access role |
| `sqlworkbench:GetResources` | **AccessDenied** ×6 | the access role |
| `sqlworkbench:ExecuteQuery` | **AccessDenied** ×1 | the access role |

**The database identity is the ACCESS ROLE, not the project role.** `GetCredentials` is called by
`awsds-sandbox-warehouse-access-avhvbqn37ty7m8`, so the session that reaches the database is the assumed
role's — which is why the `RedshiftDbUser` tag sits on that role and why layer 2 had to be attached to
both. The project role's own calls are the dropdown (`ListWorkgroups`) and the assume. This is the
answer 6h 1.4 and 6d step 7 both pointed at: *whose identity reaches the database* is neither the person
nor the project role.

**No provisioned-cluster API was called.** `redshift.amazonaws.com` in the whole window carries one
event, `DescribeIntegrations` by a Config session — no `DescribeClusters`, no `GetClusterCredentials`,
no `GetClusterCredentialsWithIAM`. So [5b](log-stage-05b-redshift-serverless.md) 1.10's third endpoint is
**not needed** for this path, and `DenyRedshiftProvisionedClusters` was never approached.

**Three statements of layer 2 are attached and unexercised**: `ListTagsForResource` (the portal checks
the admission tag somewhere this account's trail does not show), `ListNamespaces`, and the whole of the
old tag-reads policy. Lesson 20's shape, recorded rather than removed.

### The managed policy for the query editor does not cover what SMUS calls

`AmazonRedshiftQueryEditorV2NoSharing` **v9**, read 2026-10-10: 72 actions, 66 of them `sqlworkbench:`,
and **both `GetResources` and `ExecuteQuery` are absent**. So attaching AWS's own managed policy for this
surface would not have lifted the refusal — and that is why AWS's SMUS sample asks for `sqlworkbench:*`
instead. The sibling product calls actions outside the published policy for the product they belong to.

### The fix, authored from the trail rather than from the sample

`awsds-sandbox-warehouse-access-tags-<project>` is replaced by
`awsds-sandbox-warehouse-access-portal-<project>` — 2 added, 2 destroyed, nothing else touched, re-plan
`No changes`, `./aws/warehouse.py --sql` **13 pass / 1 note**. It carries:

- `redshift-serverless:GetNamespace`, scoped to `namespace/*` for the same reason the workgroup's id is a
  wildcard;
- the two measured `sqlworkbench` actions **plus the unconditional non-resource set** of that managed
  policy — the surface a session needs to exist;
- the tag reads, now with the managed policy's own condition `aws:CalledViaLast =
  sqlworkbench.amazonaws.com`, so they cannot become a general tag-enumeration grant.

**The owner-scoped half is withheld deliberately.** Saved queries, notebooks and charts carry a
`sqlworkbench-resource-owner` tag, and `sqlworkbench:*` would let one project's session read and delete
another principal's account-wide — worse again at the second project's access role (decision 8).
Narrowing the measured two further is owed once 3.3 and 3.4 have exercised the whole path.

**`checkov` refused the commit, and the finding was judged rather than waved through.**
`CKV_AWS_356` (`*` as a resource for restrictable actions) and `CKV_AWS_111` (write access without
constraints) both fired on the new document. The judgement: these `sqlworkbench` actions are **not
resource-scopable** — AWS's own managed policy puts them in a statement it names
`NonResourceLevelPermissions` with `Resource: *` — and `tag:GetResources` is an account-wide API that the
same policy also grants on `*`. The constraint that does exist is the **trust policy**: only this
project's role can assume the role, with the project id as the external id. The resource-scopable half,
the owner-tagged saved queries and notebooks, is the half deliberately withheld. Suppressed with both
reasons inside the block, per `runbooks/terraform-changes.md`; the slice scans **77 passed, 0 failed, 9
skipped**.

> **An absence from `lookup-events` shortly after the fact is not evidence.** A lookup by
> `EventName=GetResources` returned **no events**; a lookup by
> `EventSource=sqlworkbench.amazonaws.com` two minutes later returned **six of them**, same window.
> Whether that is indexing lag or an index that does not carry them, the reading is the same, and it is
> Lesson 62: the instrument has to be shown to report a presence before its silence means anything. The
> provisioned-cluster conclusion above rests on the **source** sweep for that reason, not on the name
> sweep that ran first.

### Owed

1. **[user]** a query through the connection — the Data page, or JupyterLab. The policy refusals are
   lifted; what this produces is the database user.
2. **[Claude]** `pg_user` for which spelling the platform resolved `RedshiftDbUser` to, `DROP USER` for
   the other, and the trail again for any further refusal.
3. **[user]** 3.3 proper: write a table into `lab` and read it back — and the connection's database must
   be `sandbox`, since a cross-database write does not work.
4. **[Claude]** 3.6, the two audit log groups for this session, searching `AUDITMARKER20260920`.

---

## 2026-10-10 — amendment: the previous entry read event names as actions, and the policy it authored granted nothing

*Written by Claude, same day, correcting the entry above rather than editing it. The Query editor
reading is the **user's** (*"Failed to fetch catalog", "Failed to fetch database"*); the trail readings,
the correction and its apply are Claude's.*

### What the previous entry got wrong

It recorded the refused actions as `sqlworkbench:GetResources` and `sqlworkbench:ExecuteQuery`, read from
CloudTrail's `eventName`, and granted exactly those. **Those are event names, not IAM actions.** The
denial **message** on the same events names the action being authorized:

```
User: arn:aws:sts::<Sandbox Account 1>:assumed-role/awsds-sandbox-warehouse-access-avhvbqn37ty7m8/<session>
is not authorized to perform: sqlworkbench:CreateConnection
because no identity-based policy allows the sqlworkbench:CreateConnection action
```

One event authorizes a differently-named action, and two different events authorized the same one. So
the policy applied at 03:49:40Z granted two actions nobody checks, and the next refusal was **identical
to the first** — which is the part worth carrying: the symptom does not say the grant missed.

**It also followed that the claim about the managed policy was wrong.** The previous entry said
`AmazonRedshiftQueryEditorV2NoSharing` v9 does not cover what SMUS calls, because `GetResources` and
`ExecuteQuery` are absent from it. They are absent because they are not actions. That policy **does**
carry both real ones — `DriverExecute` unconditionally and `CreateConnection` under
`aws:RequestTag/sqlworkbench-resource-owner` — so attaching it was a live option all along. It is still
not attached, for different and smaller reasons: it also brings `redshift:DescribeClusters` for a cluster
this design does not have, plus a secret-creation grant, and AWS edits a managed policy under its
holders (Lesson 49).

### Split by the apply, which is what separated signal from echo

The policy was created at **03:49:40Z**. Grouping the refusals around it:

| Window | Action refused |
|---|---|
| before 03:49:40Z | `sqlworkbench:DriverExecute` ×7 |
| after 03:49:40Z | `sqlworkbench:CreateConnection` ×12 |

So the first apply **did** work — for `DriverExecute`, which it happened to grant from the managed
policy's unconditional list. `CreateConnection` was the only one outstanding. Without the split, twelve
fresh refusals of a just-granted-looking action read as "the grant does not take".

### What the Query editor needs, from the messages rather than the event names

| Event | The action, or the layer | Principal |
|---|---|---|
| `GetResources` | `sqlworkbench:CreateConnection` ×12 | access role |
| `GetResources` | `sqlworkbench:DriverExecute` ×7, lifted | access role |
| `GetCatalogs` | `glue:GetCatalogs` ×7 — message is `An unknown error occurred`, so the action comes from the event name by necessity | access role |
| `GetNamespace` | `redshift-serverless:GetNamespace` ×1, lifted | access role |
| `GetDatabase` | **Lake Formation, not IAM**: *"Insufficient Lake Formation permission(s): Required Describe on raw"* ×8 | **project role** |

**The `raw` refusal is the perimeter working and stays refused.** The Query editor enumerates every Glue
database it can see and meets the lake's raw layer, where this project holds no `DESCRIBE`. Granting it
is a governance act under `GOVERNANCE.md`'s grant rules, with a named requester, not a fix for a
connection — and *"Failed to fetch database"* is the correct outcome for a project that may not describe
that database.

### Applied

`awsds-sandbox-warehouse-access-portal-avhvbqn37ty7m8` → **v2**, `0 added, 1 changed, 0 destroyed`,
re-plan `No changes`. It now carries `sqlworkbench:CreateConnection`, `sqlworkbench:DriverExecute`,
`glue:GetCatalogs` scoped to this account's catalog and its children, and the fifteen other
unconditional query-editor actions.

`CreateConnection` is **unconditional for now**, and the narrowing is one trail read rather than another
cycle: the managed policy guards it with `aws:RequestTag/sqlworkbench-resource-owner = ${aws:userid}`,
and whether the portal sends that tag is readable from the first **successful** call's
`requestParameters`.

### Owed

1. **[user]** open the Query editor again. `glue:GetCatalogs` and `sqlworkbench:CreateConnection` are
   live; the `raw` line will stay refused and should be read as correct.
2. **[Claude]** the trail for the next refusal, **from `errorMessage` this time**; whether the owner tag
   is sent on the successful `CreateConnection`; and `pg_user`, which is still unchanged and still owes
   the `RedshiftDbUser` answer and one `DROP USER`.

---

## 2026-10-10 — the Query editor answers, `RedshiftDbUser` resolves with an `IAMR:` prefix, and no user query reaches the audit log

*Written by Claude in the sitting that ran it. The Query editor listing is the **user's**, quoted as
reported; every trail and database reading, the `DROP USER` and the apply are Claude's, from
`awsds-infra-sandbox-1` (account `Sandbox Account 1`, permission set `InfrastructureAccess`).*

### What the project sees

The user, with the connection open in the Query editor:

```
awsdatacatalog  -> failed to fetch database
dev      -> public -> no data
sandbox  -> lab    -> no data
sandbox  -> public -> no data
warehouse -> public -> no data
```

**`sandbox → lab` is the three layers meeting.** The schema is visible to the project, which requires
`USAGE` on it, which arrives only through `sbx_lab_rw`. *"no data"* is correct: the schema holds no
tables, and writing one is 3.3.

**`awsdatacatalog -> failed to fetch database` is the designed state, not a gap.** That database is the
service's auto-mount of the Glue catalog, and it runs as the namespace role — which
[5b](log-stage-05b-redshift-serverless.md) decision 5 gave **no policy at all**. A warehouse that could
read a lake prefix directly would be a second producer into the governed lake, outside Lake Formation.
`WH-1b` is the check that keeps it that way.

### 1.4 answered: the tag is honoured, and Redshift prefixes it

`sys_query_history`, joined to `pg_user`, after the editor's first catalog walk:

| Database user | Queries | Last |
|---|---|---|
| `IAMR:datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c` | **142** | 2026-10-10 04:47:06 |
| `dbadmin` | 59 | 04:47:11 — Claude, through the Data API |

**`RedshiftDbUser` decides the database user and its value arrives prefixed `IAMR:`.** The
discriminator is clean: had the tag been ignored, the user would have been
`IAMR:awsds-sandbox-warehouse-access-avhvbqn37ty7m8`, the access role's own name, and it is not. So the
runbook's `IAMR:<role-name>` is measured rather than predicted — for a *tag value*, not for the calling
role.

The unprefixed spelling, created as insurance against the opposite answer, is **gone**: `DROP USER`
after confirming it owned no relation (`pg_class` 0) and had run no query (`sys_query_history` 0).
`WH-12` reads **1 user-role grant** again, and `./aws/warehouse.py --sql` is **13 pass / 1 note**.

### The two refusals that remain, and neither is a gap to close

| Event | What it is | Verdict |
|---|---|---|
| `GetResources` → `glue:GetDatabases`, access role ×1 | the editor enumerating Glue databases | **not granted, deliberately.** The only thing it reaches is the `awsdatacatalog` path decision 5 leaves unreachable |
| `GetDatabase` → *"Insufficient Lake Formation permission(s): Required Describe on raw"*, project role ×2 | Lake Formation, not IAM | **the perimeter working.** The project holds no `DESCRIBE` on the lake's raw layer; granting it is a governance act with a named requester |
| `GetResources` → *"Unknown resource type EXTERNAL_DATABASE"*, project role ×1 | not an authorization failure | the editor asking for the external-database type, which is the `awsdatacatalog` mount again |

### `CreateConnection` cannot be tightened the way the managed policy tightens it

The promise in the previous entry was that the owner-tag narrowing would cost one trail read rather than
another cycle. It cost the read, and the answer is **no**. A successful call's request, in full:

```json
{ "sqlworkbenchSource": "SUS",
  "connection": { "id": "arn:aws:sqlworkbench:us-west-2:<Sandbox Account 1>:connection/axsiuoykrswosw",
                  "databaseType": "REDSHIFT", "connectableResourceType": "WORKGROUP" },
  "type": "EXTERNAL_DATABASE", "maxItems": 50 }
```

**No `sqlworkbench-resource-owner` tag anywhere in it.** So
`AmazonRedshiftQueryEditorV2NoSharing`'s `CreateConnection`, guarded by
`aws:RequestTag/sqlworkbench-resource-owner = ${aws:userid}`, would not have been satisfied on this
path — and attaching that managed policy would have lifted `DriverExecute` and **left
`CreateConnection` refused**. The first entry's conclusion was therefore right in outcome and wrong in
its reason; the measured reason is this condition, not an absent action. The grant stays unconditional
and the containment is the trust policy: only this project's role may assume this role, with the project
id as the external id.

### 3.6 — no user query has ever reached the audit log, and the instrument is working

| Group | Last event | Age at reading |
|---|---|---|
| `connectionlog` | 2026-10-10T03:09:06Z | 99 min — and the workgroup was created 03:06:42Z, so this is its own startup |
| `useractivitylog` | 2026-09-21T05:43:33Z | 19 days |
| `userlog` | 2026-09-21T03:03:40Z | 19 days |

The configuration is not the explanation: the namespace exports **all three**
(`connectionlog useractivitylog userlog`) and the live workgroup reads
`enable_user_activity_logging true`.

**The absence passes Lesson 62's bar, which is why it is written down as a finding.** The instrument
demonstrably reports presences — `useractivitylog`'s last events are `user=rdsdb` health checks,
`SET QUERY_GROUP TO 'health'` and `SELECT 1` — and the marker left on 2026-09-20,
`AUDITMARKER20260920`, **is not in the group**, although the group holds events from *after* it. Today's
**142 queries** are likewise absent 40 minutes on. So twice, by two different paths — the Data API and
the portal's Query editor — a user query has produced nothing in `useractivitylog` while internal
`rdsdb` traffic arrives.

**Stage 11 must not rest its DLP feed on this group.** What remains possible is an export lag measured
in hours or days rather than minutes; the discriminator is a re-read, and it is owed. What is already
excluded is "the queries are there and nobody looked".

### Owed

1. **[user]** 3.3: write a table into `lab` from the Query editor and read it back. `lab` is visible and
   empty; this is the first write and the test `sbx_lab_rw`'s `CREATE` exists for.
2. **[user]** 3.4 from a space's JupyterLab, which is the `5439` door rather than this one — needs
   `make up ENV=sandbox GROUPS=redshift`.
3. **[Claude]** a later re-read of the three audit groups, for the lag question above.
4. **[Claude]** `WH-9`, now that a connection object exists to read.

---

## 2026-10-10 — amendment: the audit-log finding was half as strong as the previous entry claimed

*Written by Claude, same day, after a background `filter-log-events` over the whole
`connectionlog` group returned. The previous entry was written from the group's **latest event
timestamp**; this one is written from its **contents**, and one of its two claims does not survive.*

### What the full group says

155 connection records, and the two facts that matter:

- **Every one is `user=rdsdb`.** Not one user connection, by any path, in the group's whole retention
  window — not the portal's, not the Data API's.
- **The internal heartbeat fires about every 2h25m**, every day, through today: `9 Oct` at 00:59,
  03:24, 05:49, 08:14; `10 Oct` at 00:14, 02:39, and a `disconnecting session` at 03:09:06.

### The claim that does not survive

The previous entry argued that today's 142 queries being absent was evidence, because *"the group does
receive events"*. **The group's last write was 03:09:06Z and our activity was 04:17 and 04:47** — the
next heartbeat was not due until about 05:04. So the group had written nothing since before our queries,
and **a lag of tens of minutes fits every observation**. The reasoning was "it received today, so it
would have received ours", and the cadence makes that false.

`useractivitylog`'s 19-day silence has a similar reading available:
`enable_user_activity_logging` is a **workgroup** config parameter, and the `[E]` workgroup did not
exist for most of that window.

### What remains firm, and it is enough to act on

**The marker is the evidence.** `AUDITMARKER20260920`, run through the Data API on 2026-09-20, is
**absent** from `useractivitylog` — and that group holds events from **2026-09-21**, after it. No lag
explains a missing event when later events arrived. Together with 155 connection records that are
entirely `rdsdb`, the standing conclusion is unchanged: **Stage 11 must not rest its DLP feed on these
groups**, and the re-read is owed.

### The reading to carry

An absence needs a presence **of the same kind** before it is evidence. "The group received events" is
not the same statement as "the group received a user event", and the first was allowed to stand for the
second for one entry. Lesson 62 applied to its own write-up.

### One reading for free

`connectionlog` carries an `rdsdb` heartbeat on days the `[E]` workgroup did not exist — 3 through 9
October, with the estate found entirely down on the 9th. The **namespace** generates internal activity
with no workgroup at all, which is the same shape as RMS storage billing with no workgroup: `[P]` keeps
living, and a log group is not evidence that anybody's compute is up.

---

## 2026-10-10 — 3.3 done: the project wrote a table, and the shared schema turned out to share nothing

*Written by Claude in the sitting that ran it. The `CREATE TABLE` is the **user's**, from the Query
editor; every reading, the two SQL statements that follow and `WH-14` are Claude's.*

### 3.3 — the first write

The user, in the Query editor:

```sql
create table lab.hello as select 1 as n, 'it works' as note;
select * from lab.hello;
```

Read back from the admin session: `lab.hello`, one row `n=1, note=it works`, and the owner is
**`IAMR:datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c`** — the project's own database user. So the
write landed as the project's identity, not as the admin's and not as `sbx_lab_owner`'s. The three
layers have now produced an object, which is the first thing in this stage that no reading of code
could have told us.

Day's burn for the whole session: **100 RPU-seconds = 0.0100 USD**, and `WH-15` reads the last interval
`idle`.

### The shared schema shared nothing, and the baseline is worse than the plan read

Two independent reads of the new table, before anything was changed:

| Read | Result |
|---|---|
| `svv_relation_privileges` on `lab.hello` | **empty** |
| `pg_class.relacl` on `lab.hello` | **null** — owner only, no grants |
| table-level grants to `sbx_lab_rw` | **0** |
| `pg_default_acl`, whole database | **0 rows** |

`sbx_lab_rw` carries `USAGE, CREATE ON SCHEMA lab` and **nothing at table level**. So a second project
granted the same role would have had `CREATE`, written its own tables, and read **none** of this one —
not reduced access, none. The runbook's §T said project B *"can `SELECT` and `INSERT` in the schema"*;
that was wrong, and it is corrected with the measurement.

**Closed, the read half only:**

```sql
GRANT SELECT ON TABLE lab.hello TO ROLE sbx_lab_rw;
ALTER DEFAULT PRIVILEGES FOR USER "IAMR:datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c"
  IN SCHEMA lab GRANT SELECT ON TABLES TO ROLE sbx_lab_rw;
```

`SELECT` and not more: letting one project `INSERT` into or `DROP` another's table is a sharing
semantic nobody has asked for, and widening it is decision 8's territory with the argument written.
**The default privilege is per creating USER**, so a shared schema owes one statement per admitted
project — Lesson 14, and §P now carries it as step 2a.

> **`pg_default_acl` is empty on this platform, and the statement still worked.**
> `ALTER DEFAULT PRIVILEGES` reported `FINISHED` and `pg_default_acl` returned **zero rows** — twice,
> including against `pg_catalog.pg_default_acl` by column. **`svv_default_privileges` holds it**, with
> schema `lab`, object type `RELATION`, owner the project's user, privilege `SELECT`, grantee role
> `sbx_lab_rw`, `admin_option false`. A statement that reports success against a catalog that reports
> nothing is Lesson 54's shape; the resolution was to look for the platform's own view rather than
> believe either reading. It is the mirror of §S's trap, where `nspacl` is the authority and the `SVV_`
> view shows only the RBAC half.

### `WH-14`, because this failure arrives at the second project as "I cannot see their data"

`./aws/warehouse.py` gained a check that fails when a relation in a themed schema is reachable by no
role — neither through a table grant nor through a default privilege for its owner. With no table it is
a note saying the sharing shape is **untested**, which is the honest state of every sitting before this
one. **14 pass / 1 note**, and `WH-14` reads `1 relation(s), each reachable by a role through a grant
or a default privilege; 1 default-privilege pair(s) cover future tables`.

Had it existed an hour earlier it would have **failed** on `lab.hello`, which is the point: the gap was
invisible to `WH-12`, which counts schema-level grants and cannot see a table's ACL.

### 3.6 again, and the third hypothesis is the cleanest

After the write, re-read:

| Group | Last event | Age |
|---|---|---|
| `useractivitylog` | 2026-09-21T05:43:33Z | 19 days |
| `connectionlog` | 2026-10-10T03:09:06Z | **148 min** |

**The heartbeat is itself overdue.** Its cadence is about 2h25m and nothing has arrived in 2h28m, so
the reading is no longer "the export skips user activity" — it is **the export stopped at 03:09:06Z**,
for every kind of event. That explains the marker, the 142 queries and the DDL with one mechanism
instead of two, and it is the most economical reading of everything seen so far.

It is also **testable without another act**: when the next heartbeat lands, either our events land with
it — a lag, and the groups are usable — or it lands alone, and the hole is real. The firm negative is
unchanged either way: 155 connection records, every one `rdsdb`, and no user connection ever.

### Owed

1. **[Claude]** the audit re-read above, which is now a single clean question.
2. **[user]** 3.4 from a space's JupyterLab — the `5439` door rather than the Data page's, needing
   `make up ENV=sandbox GROUPS=redshift`.
3. **[Claude]** `WH-9`, now that a connection object exists to read.
4. **[user, when it matters]** decision 8, and with it whether a shared base means read-across only.

---

## 2026-10-10 — amendment: the write through the Query editor was 3.4's door, not 3.3's

*Written by Claude, same day. No new act; this corrects a label in the entry above, which matters
because the two steps exist precisely to be read apart.*

The entry above headed the `create table lab.hello` reading **"3.3 — the first write"**. It was
**3.4**. The stage separates two doors with different prerequisites, and the trail says which one
answered:

| Step | The door | What the trail showed |
|---|---|---|
| 3.3 | JupyterLab, the space's ENI to the workgroup's ENI on **`5439` inside one VPC** | **not exercised** |
| 3.4 | the project's Data page, which *"does not need the VPC path"* | `sqlworkbench` calling Redshift as an AWS service, the access role's `GetCredentials`, no VPC path |

Conflating them is the exact failure the two steps were written to prevent: a green reading on the
service door says nothing about the network door, and *"it worked"* would have closed both. **3.4 is
done; 3.3 is not.**

### What 3.3 needs, and the prerequisite is measured rather than quoted

`make up ENV=sandbox GROUPS=redshift`. Three readings make that mandatory rather than tidy:

- the `redshift` endpoint group in `vpc-egress` carries **`redshift-serverless` only**, and its own
  comment says why: *"`GetCredentials` is layer 2 of Stage 6h and the whole"* reason the group exists;
- **`redshift-serverless` is absent from the proxy's allow-list**, so there is no second path to the
  API from a compute VPC;
- `describe-vpc-endpoints` on the Sandbox VPC today returns **no redshift endpoint** — the environment
  was raised without the group.

So from a space right now, `GetCredentials` would **time out** rather than be refused — a missing
endpoint wearing a network fault's symptom (Lesson 42: a permission failure is a response, a network
failure is the absence of one).

### The script, and why it is shaped as three questions

`runbooks/redshift-connection.md` §V now carries it. It is deliberately **not** one "connect and
select": it resolves the name and reports whether the address is private, opens a raw socket on
`5439` and prints both ends, and only then authenticates — so a failure names a layer instead of
naming the attempt. The host is derived from `sts:GetCallerIdentity` rather than from `GetWorkgroup`,
so step 1 cannot fail for a permission reason and stays a clean DNS reading.

It writes `lab.hello_jupyter` rather than reusing `lab.hello`, so the two doors leave
**distinguishable objects**, and it finishes by reading `svv_relation_privileges` on the new table —
which is `WH-14`'s question asked from inside, and the first test of whether the default privilege
set earlier actually fires for a table this user creates.

`redshift_connector` is not in the image's environment, so the script installs it with `uv` into the
space's kernel. The user proposed that path and it is the right one for a measurement; the driver's
permanent home is a line in `images/dev-env/python/pyproject.toml` plus `uv lock`, since that image
refuses ad-hoc installs as a standing habit.

---

## 2026-10-10 — 3.3 attempted: the door opens, the session does not, and two of my claims were wrong

*Written by Claude at the end of the sitting. The script run and its traceback are the **user's**,
quoted verbatim; the readings that follow are Claude's, taken before the environment came down. The
user then took it down, so the open question below is tomorrow's.*

### The run

```
[ok  ] identity                           assumed-role ... SageMaker
[ok  ] 1 dns resolves                     10.20.116.172, 10.20.49.135 - private
[ok  ] 2 port 5439 opens                  169.255.254.1 -> 10.20.116.172:5439
[ok  ] 3a driver present                  redshift_connector already importable
...
InterfaceError: BrokenPipe: server socket closed. Please check that client side networking
configurations such as Proxies, firewalls, VPN, etc. are not affecting your network connection.
```

It broke inside `cur.execute(...)`, on the driver's own `begin transaction` — so **`connect()`
returned**, and the first statement killed the pipe.

### Two claims of mine the run disproved

**`redshift_connector` is already in the image.** It is not in
`images/dev-env/python/pyproject.toml`, so it arrives **transitively** — `sagemaker-studio-
dataengineering-sessions` or `aws-glue-sessions` is the likely path. My write-up said it was absent
and the install step was needed; the install step is a no-op. A transitive driver is a dependency
nobody declared, and if it is wanted it belongs in that file by name.

**Step 1's wording inferred the wrong object.** It read *"private, so the endpoint is in play"*. The
private addresses are **not** the `redshift-serverless` interface endpoint: that one has a single ENI
at `10.20.7.52`. `10.20.49.135` and `10.20.116.172` are the ENIs of `vpce-0f9698ecbcece5437`, the
**workgroup's own managed VPC endpoint**, and they carry `sg-0feeaf8a17c82c5ad` — the warehouse's
security group. Both corrected in §V, which is the one maintained copy.

### A hypothesis killed by measurement rather than written down

Lesson 40 says a private zone answers for its whole subtree, so the obvious reading was that the API
endpoint's private DNS had hijacked the workgroup's data hostname and the driver was talking to an
HTTPS endpoint on 5439 — which would produce exactly this symptom. **It is wrong**: the endpoint's
one ENI is `10.20.7.52` and neither resolved address is it. The prerequisite was also satisfied, not
missing: the endpoint is `available` with `PrivateDnsEnabled`, 22 endpoints up, so the environment
was raised with the group.

### What is firm

| Reading | Value |
|---|---|
| the name resolves to | the **workgroup's** managed endpoint ENIs, both carrying the warehouse SG |
| TCP | `169.255.254.1 -> 10.20.116.172:5439` — and the space's source is **not a VPC address**, so the container source-NATs |
| the API endpoint | `10.20.7.52`, one ENI, `available`, private DNS on — and **not** what the data host resolves to |
| `connect()` | returned, so `GetCredentials` and the startup both worked |
| workgroup | `AVAILABLE`, and `UsageLimitConsumed` has no datapoint — **no limit breach** |
| `sys_connection_log` | **no row** for this session; every row is `[local]` / `rdsdb` |
| `stl_connection_log` | **refused to a superuser** — and it answered a *missing column* first and *permission denied* second, on the same relation: validates before authorizing (Lesson 21), the same trap as `svv_schema_quota_state` |

The missing `sys_connection_log` row is **not** evidence that no session existed: every row that view
has ever held is `[local]`/`rdsdb`, so it has never been shown to record an external session. That is
the same instrument gap as the audit-export question, and Lesson 62 applies — again.

### What is open, and the discriminator is already written

Why the pipe broke, with `connect()` returning and nothing in between obviously wrong. §V now carries
a **step 2b** for it: eight bytes of PostgreSQL `SSLRequest` and one byte back. `S` means the thing on
5439 speaks the protocol and wants TLS; `N` means it speaks it without; **anything else means whatever
accepted the TCP is not Redshift**, which is the one question a driver's `BrokenPipe` cannot answer
and which no reading taken today settles.

Candidates, in the order the next sitting should take them:

1. **TLS.** The workgroup requires SSL (`WH-2`). If 2b answers `S` and the driver still breaks,
   compare `ssl=True` against an explicit `sslmode`, and read what the driver negotiated.
2. **The source address.** `169.255.254.1` is the space's container NAT, not an ENI. The handshake
   crosses it; a larger frame may not.
3. **Something between the ENI and the leader**, which 2b answering `S` and the session still dying
   would point at — and which would be the first thing in this stage no client-side change can fix.

### Owed

1. **[user]** `make up ENV=sandbox GROUPS=redshift`, then re-run §V's script — it now has 2b.
2. **[Claude]** the audit re-read, and `WH-9`.
3. **[Claude]** declare `redshift_connector` in the image's `pyproject.toml`, or decide deliberately
   that a transitive driver is acceptable.

---

## 2026-10-11 — 3.3's session works, and the two doors resolve to two different database users

*Written by Claude in the sitting that ran it. The script run, the Data Explorer navigation and the two
portal warnings are the **user's**, quoted verbatim; the database readings, the `GRANT` and the script
correction are Claude's.*

### The session that would not open yesterday opens today

```
[ok  ] 1 dns resolves       10.20.53.13, 10.20.65.84 - private
[ok  ] 2 port 5439 opens    169.255.254.3 -> 10.20.53.13:5439
[ok  ] 3a driver present    redshift_connector already importable
[ok  ] 3b session           as IAMR:user-28f1b390-...@avhvbqn37ty7m8 on sandbox
```

**The addresses are different from yesterday's** (`10.20.53.13`/`10.20.65.84` against
`10.20.116.172`/`10.20.49.135`), because the `[E]` workgroup was destroyed and rebuilt in between — new
ENIs for its managed endpoint. So yesterday's `BrokenPipe` was **not reproduced**, and nothing was
changed to fix it: it stays an unexplained single occurrence against a workgroup that no longer exists,
and step 2b is in §V for the next time. Recording it as transient rather than as solved.

The user also navigated `Connections → Redshift → sandbox → lab → tables → hello → [n, note]` in the
Data Explorer, so the metadata path works from a space too.

### The finding: the grantee depends on the door

| Door | Database user |
|---|---|
| the Data page / Query editor, via the access role's `RedshiftDbUser` tag | `IAMR:datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c` — **per project** |
| JupyterLab, the project role straight to `5439` | `IAMR:user-28f1b390-0041-7068-8cc7-9ccef94277d1@avhvbqn37ty7m8` — **per person** |

That `28f1b390-…` is the **Identity Center user id**, the same one that appeared in the portal's
session name at 6h 3.2, and `@avhvbqn37ty7m8` is the project. `pg_user` now holds **three** `IAMR:`
users, and the new one was **auto-created at first connect holding nothing**:

```
IAMR:datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c           sbx_lab_rw
IAMR:user-28f1b390-0041-7068-8cc7-9ccef94277d1@avhvbqn37ty7m8  (no role)
```

So **a `GRANT` made for one door does not serve the other**, and this door's grantee could not have been
pre-made: it does not exist until the person first connects. 6h 1.4 asked whether layer 3's user is per
project or per person and the answer is **both, decided by the door** — which is the one shape neither
the plan nor the runbook allowed for. Step 3.5's question, asked again from the other side, has a
different answer.

**Unblocked for now with the per-person `GRANT`**, so 3.3 can finish:

```sql
GRANT ROLE sbx_lab_rw TO "IAMR:user-28f1b390-0041-7068-8cc7-9ccef94277d1@avhvbqn37ty7m8";
```

**That is a stopgap and must not become the procedure.** It is one statement per *person* per schema,
for a user that cannot exist before their first connection — the identity seam `conventions.md` forbids,
and Lesson 14 at its worst. The mechanism that fits is **`RedshiftDbRoles` on the project role**: the
tag maps database roles to the user Redshift creates at first sign-in, so nobody is granted anything by
hand. It is the mechanism this stage **deliberately refused** for the access role on 2026-09-21, because
a role name that does not exist is silently ignored; on this door it is the only option that does not
grow with headcount, and the silent-ignore is answered by reading the grants back rather than by
avoiding the tag. **Not applied**: it is a tag on a role SMUS owns, it changes who holds what in the
database, and whether it binds a user that already exists is unmeasured. It belongs with decision 8.

### The two portal warnings, attributed

| Warning | Reading |
|---|---|
| `autocompleteMsg.getMetadataErrorAccessDenied` | `glue:GetDatabase` denied ×6 to the project role in the same window — the **Lake Formation** `Required Describe on raw` refusal already recorded. The autocomplete enumerates databases and meets the lake's raw layer. The perimeter, surfacing as a UI string |
| `Redshift Clusters is unreachable. Please contact your admin.` | **`redshift.amazonaws.com` carries no events at all** in the window. The UI complains about provisioned clusters without calling the API, so there is nothing to grant and nothing denied here. Cosmetic, and `DenyRedshiftProvisionedClusters` was not approached. The `lookup-events` caveat applies: a source sweep found nothing, which is the better instrument, but an absence is still an absence |

### Two bugs of mine in the script, both fixed in §V

**`inet_server_addr()` returns NULL on Redshift Serverless**, and the script passed `'None'` to
`ipaddress.ip_address`, so it raised `ValueError` and never reached the write. The address that
identifies this door was always the **socket's peer** from step 2, which the script already had; it now
judges that instead and names the local address as the container's NAT rather than an ENI.

And the script now **names the per-person grantee when it sees one**, as a `warn`, with the pointer to
`RedshiftDbRoles` — so the next person to run it meets the finding rather than a permission error.

### Owed

1. **[user]** re-run §V's script. With the grant above and the crash fixed it should reach the write;
   `3e` then reads whether the default privilege fires for a table this *per-person* user creates, which
   is a different owner from the one the default privilege names.
2. **[Claude, with decision 8]** `RedshiftDbRoles` on the project role, or an argued alternative.
3. **[Claude]** the audit re-read, and `WH-9`.

---

## 2026-10-11 — 3.3 is done over `5439`, and read-across cannot be made declarative while the grantee is per person

*Written by Claude in the sitting that ran it. The script run is the **user's**, quoted verbatim; the
`WH-14` reading, `EXC-15` and the analysis are Claude's.*

### 3.3, closed

```
[ok  ] 2b speaks redshift      SSLRequest accepted - TLS required, as the workgroup is set
[ok  ] 3b door is the VPC one  peer 10.20.65.84
[warn] 3b grantee is per PERSON
[ok  ] 3c write and read       [1, 'written over 5439 from jupyterlab', 'IAMR:user-28f1b390-...']
[ok  ] 3d the role behind it   ['sbx_lab_rw']
[FAIL] 3e readable by the role ()
```

**Both doors are now exercised and read apart**, which is what 3.3 and 3.4 were written for: the Data
page reaches the warehouse as an AWS service with no VPC path, and this door is the space's own socket
to a private address on `5439`, with `2b` confirming the thing listening speaks the Redshift wire
protocol and requires TLS. The write is `lab.hello_jupyter`, owned by the per-person user.

### 3e failed, and it failed as predicted

The default privilege set on 2026-10-10 names **one owner**, `IAMR:datazone_usr_role_…`. This table was
created by `IAMR:user-28f1b390-…@avhvbqn37ty7m8`, so it does not fire. The gap was predicted before the
run and left open on purpose: granting it would have made `3e` green and hidden the structure.

`WH-14` now **fails for real**, exit 2, naming the relation and its owner — the first time that check
has reported anything but a pass, and the reason a check that has only ever passed is a claim.

### The structural finding: two per-principal halves, one declarative answer

A shared schema needs both, and they do not have the same shape:

| Half | Mechanism | Per what | Declarative? |
|---|---|---|---|
| the role in the session | `GRANT ROLE`, or **`RedshiftDbRoles`** on the sign-in role | per person on this door | **yes**, through the tag at first sign-in |
| read-across on what somebody wrote | `ALTER DEFAULT PRIVILEGES FOR USER` | **per creating user** | **no** — there is no `FOR ROLE`, no wildcard, and no tag |

So while the grantee is per person, **read-across cannot be made declarative at all**: every mechanism
names a principal, and the set of principals is the headcount. The remaining options are a recurring
`GRANT SELECT ON ALL TABLES IN SCHEMA` (one statement, but tables written between runs are unreadable)
or per-person statements forever.

### The fork, and it belongs to decision 8

**`RedshiftDbUser` on the project role collapses both doors onto one database user.** The Data page
already resolves to `IAMR:<the project role's name>` because the **access role** carries that tag; the
JupyterLab door resolves per person only because the project role carries **no** tag. Putting
`RedshiftDbUser=datazone_usr_role_<project>_<env>` on the project role would make `GetCredentials`
resolve the same way from either door — and then:

- one owner for every table in the schema, so **one** default privilege covers it;
- one `GRANT ROLE`, already applied;
- one row in the register, and `WH-14` green for a structural reason rather than a per-person patch.

**The price is attribution inside the database.** Every person's queries would run as one database
user, so `sys_query_history` could no longer tell people apart; only CloudTrail would, through the
session name and the source identity the access role's trust policy already propagates. That is a real
trade — per-person accountability in the database against a shared schema that works — and it is the
user's to make, not least because it touches a role SMUS owns.

**Unmeasured, and cheap to measure:** whether the tag on the project role does change what
`GetCredentials` resolves to on this door. One tag, one reconnect, one `pg_user` read.

### Left red on purpose

`EXC-15` records `WH-14`'s failure with its reason and its revision trigger, so the red is expected and
owned rather than noise. Closing it as it stands is two statements, both per person, and that is the
thing the exception exists to avoid doing by reflex.

### Owed

1. **[user]** decision 8, now with a concrete fork and a measured price.
2. **[Claude]** the audit re-read, and `WH-9`.
3. **[Claude]** declare `redshift_connector` in the image's `pyproject.toml`, or accept a transitive
   driver deliberately.

---

## 2026-10-11 — decision 8a's option A is dead, and the platform was already asking for the answer

*Written by Claude in the sitting that ran it. The user approved option A; the measurements below
**killed it** and found the mechanism SMUS already expects, which is applied and awaiting one reconnect
to be proven.*

### Option A cannot work, and the reason is a session tag

Option A was *"put `RedshiftDbUser` on the project role so both doors resolve to one per-project
database user"*. Two readings, in this order:

**The project role already carries the tag, and SMUS set it:**

```
RedshiftDbUser    user-project@avhvbqn37ty7m8
```

Eighteen tags in all, every one the service's — `AmazonDataZoneProject`, `AmazonDataZoneEnvironment`,
`EnableGlueWorkloadsPermissions`, `RedshiftDbUser`. So the premise that the project role carried no tag
was wrong.

**And the tag that decides the user is a SESSION tag, not the role's.** The `AssumeRole` that creates a
space's session:

```
roleSessionName: 28f1b390-0041-7068-8cc7-9ccef94277d1@5hkjdsy3umpi1c
tags: dz=true
      RedshiftDbUser  = user-28f1b390-0041-7068-8cc7-9ccef94277d1@avhvbqn37ty7m8
      RedshiftDbRoles = datazone_env_5hkjdsy3umpi1c
      datazone:userId = 28f1b390-0041-7068-8cc7-9ccef94277d1
```

A session tag overrides the role's, so **editing the role's tag changes nothing**. The per-person user
is SMUS passing the person's identity at assume time, deliberately, every session. Option A is not a
trade-off to weigh; it is unavailable. And there is no home for it in Terraform either:
**`aws_iam_role_tag` does not exist in the AWS provider** (`Invalid resource type`, measured), so a tag
on a role this repository does not create has no declarative place to live.

Neither `GetCredentials` call names a database user — `{"dbName": "sandbox", "workgroupName": …}` from
the project role, `{"durationSeconds": 3600, "workgroupName": …}` from the access role — so the tag is
the only input, which is why this mattered.

### What the same reading handed over: `RedshiftDbRoles` is already being passed

`RedshiftDbRoles = datazone_env_5hkjdsy3umpi1c` — the project's **environment id**, prefixed. SMUS is
already asking Redshift to map a database role of that name to the per-person user at sign-in. It did
nothing because **the role did not exist**: `svv_roles` held `sbx_lab_rw` and the six `sys:` roles and
no `datazone_env_*`. AWS's own sentence covers it exactly — *"in a case where you pass a role name that
doesn't exist in the database, it's ignored"*. Silently, which is why nobody could have seen it.

So the mechanism this stage **refused on 2026-09-21** — `RedshiftDbRoles`, refused because a wrong name
is ignored without a sound — turns out to be the one the platform drives itself, and the silent ignore
was not hypothetical: it had already happened and produced the per-person user holding nothing.

### Applied, and it is two statements

```sql
CREATE ROLE datazone_env_5hkjdsy3umpi1c;
GRANT ROLE sbx_lab_rw TO ROLE datazone_env_5hkjdsy3umpi1c;
```

Role-to-role nesting is supported here and was read before relying on it (`sys:dba -> sys:operator`).
The name is **one per project environment**, which is the brief's own grain — *"access is given to a
project profile"* — and it does not grow with headcount: every person's auto-created user receives
`datazone_env_<env>` from the session tag, and `sbx_lab_rw` through it.

**The per-person stopgap was revoked on purpose** —
`REVOKE ROLE sbx_lab_rw FROM "IAMR:user-28f1b390-…"` — because leaving it would mask the very thing
being tested. State before the reconnect: the nested role exists, the per-person user holds **nothing**,
the Data page's per-project user still holds `sbx_lab_rw`.

**Pending**: one reconnect from JupyterLab. If the mechanism fires, `svv_user_grants` gains a row nobody
wrote. If it does not, the role name or the sign-in-time mapping is wrong and the next candidate is the
recurring `GRANT`.

### What this does not solve

**Read-across is untouched.** `ALTER DEFAULT PRIVILEGES` is still per creating user, with no `FOR ROLE`,
no wildcard and no tag, and nesting roles does not change who owns a table. `EXC-15` stands, and
`lab.hello_jupyter` is still readable by no role. The role half is now declarative and the ownership
half is not — which is a sharper statement of the problem than the one decision 8a opened with.

---

## 2026-10-11 — the `RedshiftDbRoles` mapping does not apply to a user that already exists

*Written by Claude in the sitting that ran it. The script run is the **user's**, quoted verbatim.*

### The result

```
[ok  ] 3b session              as IAMR:user-28f1b390-...@avhvbqn37ty7m8 on sandbox
[warn] 3b grantee is per PERSON
ProgrammingError: {'S': 'ERROR', 'C': '42501', 'M': 'permission denied for schema lab', ...}
```

With `datazone_env_5hkjdsy3umpi1c` created and nested over `sbx_lab_rw`, and the per-person stopgap
revoked, the reconnect **granted nothing**: `svv_user_grants` still held one row, the Data page's
per-project user. So the session tag `RedshiftDbRoles` did not map on this connection.

**AWS's own wording predicts it**: *"when a user signs in **for the first time** to an Amazon Redshift
Serverless database, an associated database user is created **and mapped** to the matching database
roles"*. The mapping is part of **creating** the user. This user was created on 2026-10-11, before the
role existed, so there was nothing to map then and nothing re-maps now.

**The test is set up rather than argued**: `lab.hello_jupyter` dropped — it was owned by that user, so
the user could not be dropped while it stood — then `DROP USER` on the per-person user. `pg_user` now
holds five, none of them the person's. One reconnect recreates it, and whether it arrives holding
`datazone_env_5hkjdsy3umpi1c` is the whole question.

Incidentally this also clears `EXC-15`'s subject: the unreadable table is gone. The exception stays
open, because the structural gap it records is not the table.

### A design error of mine the run exposed

`3d` read the session's roles and ran **after** `3c`, the write that depends on them. So the permission
failure arrived as a driver traceback instead of a verdict naming the layer — which is the one thing
this script exists to avoid, violated in the single place it mattered. Reordered in §V: the roles are
read first, an empty result says in words what will fail next and why, and the write is wrapped so a
refusal prints a verdict. The in-code comment still claiming `redshift_connector` is absent from the
image is corrected too.

### What this means if the reconnect works

The mechanism becomes: **a database role named `datazone_env_<environmentId>` must exist before anybody
in the project connects for the first time.** That is a real ordering constraint and it belongs in §P —
a person who connects before the role exists gets a user that is permanently unmapped, and the
correction is a `DROP USER` that cannot run while they own anything.

### What this means if it does not

`RedshiftDbRoles` is not usable here at all, and what is left for the per-person door is the per-person
`GRANT` (`conventions.md`'s seam, with `WH-14` as the guard) or a recurring one. Decision 8a would then
have no declarative option for either half, which is worth stating plainly rather than leaving as a
hope.

---

## 2026-10-11 — `RedshiftDbRoles` is not on the space's session at all, and I read it off the wrong one

*Written by Claude in the sitting that ran it. The script run is the **user's**, quoted verbatim. This
entry corrects a misreading of mine from earlier the same day.*

### The result, and it is clean now that the script diagnoses before it acts

```
[FAIL] 3c the roles this session holds    none.
[FAIL] 3d write and read                  permission denied for schema lab
```

The per-person user **was** recreated by the reconnect — `pg_user` holds it again — and it came back
holding **nothing**, with `datazone_env_5hkjdsy3umpi1c` existing beforehand and nested over
`sbx_lab_rw`. So the mapping did not fire at creation either, and the "mapped at first sign-in"
hypothesis is dead too.

The script's reordering earned itself immediately: the failure arrived as two verdicts naming the layer
instead of a driver traceback.

### Why, and the answer was in the session names

Two `AssumeRole` records on the project role, with **different tag sets**:

| Session name | Tags |
|---|---|
| `28f1b390-…@5hkjdsy3umpi1c` — the **portal's** | `dz`, `RedshiftDbUser`, **`RedshiftDbRoles`**, `datazone:userId` |
| `SageMaker` — the **space's** | `datazone-domainId`, `datazone-userId`, `RedshiftDbUser`, `datazone:userId` |

**`RedshiftDbRoles` is passed by the portal's session and not by the space's.** So the JupyterLab door
never carried the tag, the role I created was never asked for, and nothing was broken — the mechanism
was never offered on that door.

**This was my misreading.** On 2026-10-11 I read the tag set off an `AssumeRole` record and attributed
it to the space's session. Both records were in the same output, with their session names visible, and I
took the one that suited the hypothesis. `transitiveTagKeys` is `None` on both, so nothing survives a
further chain either.

### What that settles about decision 8a

**There is no declarative mechanism for the JupyterLab door.** Exhausted, each for a measured reason:

| Candidate | Why not |
|---|---|
| `RedshiftDbUser` on the project role | the **session** tag overrides it, and SMUS sets it per person on every assume |
| `RedshiftDbRoles` on the session | **not passed** on the space's session |
| `RedshiftDbRoles` as a role tag | would need a tag on a SMUS-owned role, and `aws_iam_role_tag` does not exist in the provider; AWS's own procedure for that path also wants `tag:GetResources` on the signing identity, which the project role does not hold |
| `ALTER DEFAULT PRIVILEGES` for read-across | per creating user, no `FOR ROLE`, no wildcard, no tag |

So both halves are non-declarative on that door, which is the plain statement decision 8a needs rather
than another candidate.

### `datazone_env_5hkjdsy3umpi1c` is kept, and it is unexercised

It stays because the **portal's** session does pass the tag, so a project-role connection initiated
from the portal would use it — the Data Explorer's path is the candidate. Nothing has exercised it, and
that is recorded rather than implied: an object kept for an unproven reason is exactly what this
estate dislikes, and the alternative is one `DROP ROLE`.

### What is left for the per-person door

Two shapes, and the choice is the user's:

1. **One `GRANT ROLE sbx_lab_rw TO "IAMR:user-<id>@<project>"` per person**, written the first time that
   person connects. Small per act, forgettable (Lesson 14), and `WH-14` plus an empty `3c` are the
   guards that find the one nobody wrote. The user cannot be pre-made, so this is always after the fact.
2. **A reconciler** that grants the theme role to every `IAMR:user-%@<projectId>` it finds and
   `GRANT SELECT ON ALL TABLES IN SCHEMA` beside it — one piece of logic covering **both** halves,
   idempotent, catching new people without anybody remembering. The cost is a recurring act against the
   warehouse, which is the shape decision 3 refused for `lineageSync`, and it needs a runner this
   estate has not chosen yet.

---

## 2026-10-11 — the per-project grantee is reachable from a space after all, by assuming the access role

*Written by Claude in the sitting that ran it, after the user asked whether access can be configured
for the project role at all. The question was right and my framing had been wrong.*

### The distinction I had been collapsing

**On the IAM side, access IS configured on the project role and is exercised.** Layer 2 —
`GetCredentials`, `GetWorkgroup`, `ListTagsForResource`, `sts:AssumeRole` — is attached to
`datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c`, and it is how a session is minted at all.

**Redshift, though, grants to database users and never to an IAM role.** Which database user a session
becomes is decided by the caller's `RedshiftDbUser` tag. So *"configure access for the project role"* is
already true in IAM and is not expressible inside Redshift — and the three sittings above read that as
"not possible", which was the wrong conclusion from a right observation.

### What the Data page was proving the whole time

The Data page resolves to `IAMR:datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c` — the per-project
database user — because the **access role** carries that tag. So a per-project grantee is not
hypothetical: it has been in use since 2026-10-10.

The three pieces that make it reachable from a space were all already in place, read rather than
assumed:

| Piece | Value |
|---|---|
| the access role's tag | `RedshiftDbUser = datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c` |
| its trust policy | the project role may `sts:AssumeRole` with `sts:ExternalId = avhvbqn37ty7m8` |
| layer 2 on the project role | `AssumeThisProjectsAccessRole` → `sts:AssumeRole` on that ARN |

**And the piece that makes it work is the one I had filed as a secondary detail:
`transitiveTagKeys` is `None`.** The space's per-person `RedshiftDbUser` session tag therefore does
**not** follow into a chained session, so inside the access role's session its own tag governs — and
the database user becomes the per-project one, which already holds `sbx_lab_rw` and is already the owner
the schema's default privilege names.

So **nothing in AWS has to change**. What changes is how a notebook connects: assume the access role
first, then hand those credentials to the driver. It is a convention, not a configuration.

### Written as step 4 of §V, so one run compares the two chains

The script now connects twice in the same session: directly as the project role (the per-person
grantee), and through the access role (the per-project one), printing `current_user`, the roles held and
whether the schema's default privilege fires on a table the second session writes. Two grantees, one
run, no inference between them.

**Unproven until that run.** Every input is measured and the conclusion follows from them, but the
resolution itself has not been observed, and this stage has already spent three sittings on mechanisms
that were sound on paper. `4b` is the line that settles it.

### What it would mean

Decision 8a's answer would become: **both doors use the per-project grantee**, with the JupyterLab door
reaching it by a documented two-line chain. Then one role grant, one default privilege, one register
row, `WH-14` green structurally, and **no per-person statement anywhere** — the shape option A wanted
and could not have, arrived at from the other end. `EXC-15` would close.

The costs, stated rather than discovered later:

- **in-database attribution goes**, exactly as option A would have cost it: every notebook that takes
  the chain runs as one database user. CloudTrail keeps the person — the trust policy's
  `sts:SetSourceIdentity` on `${aws:PrincipalTag/datazone:userId}` is there for that, and the chained
  `AssumeRole` is itself an attributable event.
- **it is a convention, so it can be ignored.** A notebook that connects directly still gets the
  per-person user and still fails on the schema. The guard is an empty `3c` and `WH-14`, not a control.
- **a helper belongs in the image** if this becomes the house path, which is a line in
  `images/dev-env/python/` and a rebuild rather than something this stage can close.

---

## 2026-10-11 — amendment: step 4 reintroduced the defect step 3 had just been fixed for

*Written by Claude, same day, on re-reading its own code before explaining it.*

Step 3 was reordered earlier today because a diagnostic ran after the act that depended on it, so a
permission failure arrived as a driver traceback instead of a verdict naming a layer. The step 4 written
immediately afterwards carried the same fault **twice**:

- **`4c` said `ok` unconditionally.** `say("4c roles", "ok", str(roles))` prints `ok []` for a session
  holding nothing — a verdict that cannot fail is not a verdict, which is the sentence `WH-14` exists
  under and which Lesson 13 states.
- **its write was not wrapped**, so a refusal there would be a traceback, exactly as `3d`'s was before
  the reorder.

Both fixed: `4c` fails on an empty role list and says what an empty list would mean, the write is
wrapped and reports a verdict, and the privilege reading moved to `4e` so the write has a line of its
own. The chained table is `hello_jupyter_via_access` rather than `…_viaccess`, which read as a word.

**The pattern is worth the entry.** Three instances in one sitting, each written minutes after the one
before was corrected: a check whose verdict is a constant, and an act whose failure escapes as an
exception. The script's whole purpose is that a failure names a layer, and the author of that purpose
broke it three times. What catches it is reading the code back before handing it over, which is the only
reason this entry exists rather than another run reporting a traceback.

---

## 2026-10-11 — step 3's exit killed step 4, and the script's control flow was the fourth defect of the day

*Written by Claude in the sitting that ran it. The run is the **user's**.*

### What happened

```
[FAIL] 3d write and read   permission denied for schema lab
SystemExit: no write, so 3e has nothing to judge
```

Step 4 never ran. It shares nothing with step 3 — it opens its own session through a different
identity chain — and it was the measurement the whole sitting was for. `raise SystemExit` was correct
for skipping `3e` and wrong for everything after it.

**And `SystemExit` is the wrong mechanism in a notebook at all**: it prints `An exception has occurred,
use %tb` rather than exiting quietly, so every one of the five in this script produced noise where a
verdict belonged.

### Rewritten rather than patched again

Four defects of the same family appeared in one day — a diagnostic after the act it diagnoses, a verdict
hardcoded to `ok`, an unwrapped write, and now a fatal exit across independent steps — each introduced
minutes after the previous was fixed. Patching had stopped working, so steps 3 and 4 are one rewritten
section:

- **every step is guarded, none is fatal.** The only `SystemExit` left is the identity read, labelled in
  the code as the one deliberate exception: the workgroup host is derived from the account id, so
  without an identity there is nothing to measure rather than something to report.
- **the two sessions share one `measure()`**, so the per-person and per-project chains are judged by
  identical code and cannot differ by a typo in one copy (Lesson 33 in miniature).
- **`open_session(creds=None)`** is the only place the driver is called; passing chained credentials is
  the single difference between the doors.
- **sub-steps are numbered** `3c`..`3f` and `4c`..`4f`, because the sequence of verdicts is the output's
  whole value and `3 the grantee` after `3b` read as a mistake.
- the new table in step 4 is `hello_jupyter_via_access`, so three chains leave three distinguishable
  objects: `hello` from the Data page, `hello_jupyter` from the direct session, and this one.

### What the run did establish

Steps 1, 2, 2b, 3a and 3b are green again, `3c` names the per-person grantee, `3d` reports no roles, and
`3e` fails as `permission denied for schema lab`. That is the third consistent reading of the same
thing: **on the JupyterLab door, as the project role, there is no grant and no mechanism that supplies
one.** Nothing in this entry changes that; it changes only whether the script gets far enough to measure
the alternative.

---

## 2026-10-11 — decision 8a answered: the chained session lands on the per-project grantee and the default privilege fires

*Written by Claude in the sitting that ran it. The run is the **user's**, quoted verbatim; the
confirmations, the `EXC-15` closure and the runbook change are Claude's.*

### The measurement

```
[ok  ] 4a assumed the access role    the per-project grantee's credentials
[ok  ] 4c the grantee                IAMR:datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c - per PROJECT
[ok  ] 4d the roles it holds         ['sbx_lab_rw']
[ok  ] 4e write and read             [1, 'IAMR:datazone_usr_role_...', '4']
[ok  ] 4f readable by a role         (['sbx_lab_rw', 'SELECT'],)
```

Four things in one run, each of which had been a claim:

1. **a space can reach the per-project grantee** — the chain is permitted and resolves;
2. **the per-person `RedshiftDbUser` session tag does not follow the chain**, which `transitiveTagKeys:
   None` predicted and nothing had shown;
3. **that user already holds `sbx_lab_rw`** — nobody granted it anything for this;
4. **the schema's default privilege FIRES** on a table the chained session writes, so read-across needs
   no per-person statement.

`3c`–`3e` in the same run are the control: the direct session is still per person, still holds no role,
still fails `permission denied for schema lab`. Two chains, one run, side by side.

Estate level: `./aws/warehouse.py --sql` **14 pass / 1 note**, exit 0, and `WH-14` reads
*"2 relation(s), each reachable by a role through a grant or a default privilege"*.

### Decision 8a, taken

**Both doors use the per-project database user; the JupyterLab door reaches it by assuming the access
role.** Nothing in AWS changed for it — the tag, the trust policy and layer 2's `sts:AssumeRole` were
all already in place, which is why this is a convention in how a notebook connects rather than a
configuration. §P gains step 3a and `EXC-15` is **closed**.

What it costs, as stated before it was taken rather than discovered after:

- **in-database attribution** is per project, not per person. CloudTrail keeps the person: the chained
  `AssumeRole` is an attributable event and the trust policy's `sts:SetSourceIdentity` on
  `${aws:PrincipalTag/datazone:userId}` exists for exactly this.
- **the chain is a convention with a loud failure, not a control.** A notebook that connects directly
  gets a user holding nothing and fails at the schema. The guards are that failure and `WH-14`.
- **a helper belongs in the image** if this becomes the house path — a line in
  `images/dev-env/python/` and a rebuild, outside this stage.

### The per-person user stays, holding nothing

`IAMR:user-28f1b390-…@avhvbqn37ty7m8` is in `pg_user` with no role, and that is the **correct** state:
it is recreated by any direct connection and grants nothing to anybody. Dropping it buys nothing and it
returns on the next notebook that skips the chain.

### A correction to 2026-10-10's reasoning

That entry called `relacl = null` and an empty `svv_relation_privileges` **two independent reads**
proving the table had no grants. They are not independent: measured today, two tables each carrying
`sbx_lab_rw / SELECT` in `svv_relation_privileges` read **`relacl = (none)`**. The legacy ACL column
cannot see a grant made to a role at all. The conclusion that day was still right, because the `SVV_`
view was also empty — but half the support for it was a column incapable of showing the thing, and a
corroboration that cannot disagree is not one.

### One more verdict message of mine that only read correctly when it failed

`4f` printed *"empty means no default privilege names THIS owner"* **while reporting a non-empty
result** — the fifth message of the day whose wording assumed its own failure branch. Fixed to say what
each outcome means.

---

## 2026-10-11 — §J for a notebook, `redshift_connector` declared in the image, and the last two 6h readings

*Written by Claude in the sitting that ran it, at the user's instruction to add a notebook recipe to the
runbook, take the remaining 6h readings, and make the AWS stack importable in a new notebook by default.*

### §J — running SQL from a notebook

New section in `runbooks/redshift-connection.md`, for a data scientist rather than for an instrument.
It carries the connection as a reusable `connect()`, parameterised statements, `fetch_dataframe()`, the
commit rule, what a query costs, and the readings that mislead. Three things in it are measurements
from this stage rather than documentation:

- **the chain is the recipe**, not an alternative: connecting directly lands on a per-person user
  holding nothing, and the section says what `select current_user` answers in each case;
- **the driver does not autocommit** — it opens `begin transaction` itself, so a `create` without
  `conn.commit()` is lost;
- **the cost is per query**, with a 60-second minimum charge, so a cell re-run fifty times while
  debugging is fifty minimum charges. An idle session is free, which `WH-15` measures.

The table of misleading readings collects what cost this stage time: a padded `current_user`, a NULL
`inet_server_addr()`, a `relacl` blind to role grants, an empty `pg_default_acl`, a refused
`stl_connection_log`, and the driver's `KeyError` appearing above the real error in a traceback.

### The image: declared, not inherited

`redshift-connector` is now a line in `images/dev-env/python/pyproject.toml`, and `uv lock` changed
**two lines** — the dependency entry and its `requires-dist` twin. Nothing re-resolved, because the
package was **already in the lock**: it arrives through `amazon-sagemaker-sql-execution`, which
`amazon-sagemaker-sql-magic` pulls in. So `import redshift_connector, boto3` worked by accident and now
works by declaration; a resolution change can no longer remove it without a line of that file moving.

**The rebuild is owed.** The declaration is in the lock; the image a space runs is still
`default-v0.4.0`, and nothing changes in a notebook until `dev-env.md`'s chain runs. Nothing is broken
in the meantime — the package is installed either way today.

> I had written that the driver was **absent** from the image, twice, before the user's run printed
> `redshift_connector already importable`. The pyproject was the file I read and the lock was the file
> that answered.

### `WH-9` is a permanent note

`datazone list-connections` is refused to this account's `InfrastructureAccess` role a **third** time:
*"User is not permitted to perform operation: ListConnections"* — DataZone's own authorization layer,
not IAM, because that identity is not a project member. There is no `aws sqlworkbench` CLI either. So
6h 6.2's `WH-9` can never read the connection object, and the check now says so instead of leaving the
step looking unfinished. **14 pass / 2 notes**, the other being `WH-13`.

### `EXC-16` — the audit export has stopped, and that is a simpler claim than the one I made twice

| Group | Last event | Age at reading |
|---|---|---|
| `connectionlog` | 2026-10-10T03:09:06Z | **1047 min** |
| `useractivitylog` | 2026-09-21T05:43:33Z | 28,253 min |
| `userlog` | 2026-09-21T03:03:40Z | 28,413 min |

The heartbeat had fired every ~2h25m for days, including on days the `[E]` workgroup did not exist.
Seven intervals are now missing, across a day holding 142+ queries, DDL through two different doors and
a workgroup up throughout. **So the export is stopped, not lagging**, and the groups carry no event of
*any* kind since that moment — which is a different and simpler claim than the two I wrote before, both
of which were about user activity specifically.

**The workgroup was created 03:06:42Z and the export stopped 2.4 minutes later.** That is a correlation
and it is recorded as one. The discriminator is the next workgroup rebuild: if the heartbeat resumes
with it, the export dies when an `[E]` workgroup appears; if it does not, something else stopped.

Stage 11 must not rest its DLP feed on these groups, and `AUDITMARKER20260920` never landed either.

---

## 2026-10-10 — amendment: the entries headed 2026-10-11 were written on 2026-10-10

*Written by Claude, from this repository's history and one reading inside the entries themselves; no
AWS call.*

The ten entries from *"3.3's session works"* to *"§J for a notebook"* are headed **2026-10-11**, and so
are the dates inside them. **Every one was written on 2026-10-10.** The commits that first carry them:

| Entry | Commit time (UTC) |
|---|---|
| 3.3's session works, and the two doors resolve to two different database users | 2026-10-10 16:21:59 |
| 3.3 is done over `5439` | 2026-10-10 16:58:19 |
| decision 8a's option A is dead | 2026-10-10 17:16:53 |
| the `RedshiftDbRoles` mapping does not apply to a user that already exists | 2026-10-10 17:57:39 |
| `RedshiftDbRoles` is not on the space's session at all | 2026-10-10 18:18:29 |
| the per-project grantee is reachable from a space | 2026-10-10 18:25:11 |
| amendment: step 4 reintroduced the defect | 2026-10-10 18:53:05 |
| step 3's exit killed step 4; decision 8a answered; §J for a notebook | the squash merge, 2026-10-10 21:06:05, an upper bound |

The last entry corroborates it from inside: `connectionlog`'s last event, 2026-10-10T03:09:06Z, was
**1047 minutes** before that reading, which puts the reading at 2026-10-10T20:36Z, before the merge and
still the 10th in UTC and on the laptop's clock (UTC−3).

So every **2026-10-11** in this file reads **2026-10-10**, and *"yesterday"* in *"3.3's session works"*
is the same day: the `BrokenPipe` attempt it compares against was committed at 06:45:33Z, about ten
hours earlier. The entries stay as written. The documents that had copied the date — the stage file,
`docs/AWS_STATE.md`, `docs/plan/lessons.md`, `runbooks/redshift-connection.md`, `aws/warehouse.py`,
`CLAUDE.md` and this log's index row — are corrected in the change that adds this entry.

---

## 2026-10-17 — the audit export carries nothing while a workgroup exists, and CloudTrail names the person on every door

*Written by Claude in a session with the environment down, at the user's request to advance what needs
no environment. Every reading is Claude's own, as `awsds-infra-sandbox-1` (account `<Sandbox Account 1>`,
permission set `InfrastructureAccess`), and every call is a read: CloudWatch Logs Insights over the three
audit groups, `filter-log-events`, `describe-log-streams` and CloudTrail `lookup-events`. Insights
scanned about 0.6 GB in all, under 0.01 USD.*

### `EXC-16` — what the three groups hold over their retention

Logs Insights over each group's whole 30-day retention, read between 21:10Z and 21:46Z:

| Group | Records | Stream: first → last event (records) |
|---|---|---|
| `connectionlog` | 533,001 | `awsds-sandbox-warehouse`: 2026-09-20 06:03:52 → 06:16:11 (737); 2026-09-21 03:00:05 → 05:43:33 (3,511). `default`: 2026-09-23 05:50:33 → 06:25:12 (880); 2026-09-25 00:56:43 → 2026-10-10 03:09:06 (439,374); 2026-10-12 23:28:07 → 2026-10-16 01:58:00 (88,499) |
| `useractivitylog` | 11,213 lines | `awsds-sandbox-warehouse` only: 2026-09-20 06:03:54 → 06:16:11; 2026-09-21 03:00:05 → 05:43:33 |
| `userlog` | 1 | 2026-09-21 03:03:40: the `create` of `IAMR:datazone_usr_role_<project>_<env>` |

The workgroup's lifetimes over the same window, from CloudTrail `CreateWorkgroup` and the first
`DeleteWorkgroup` of each teardown:

| Created | Deleted |
|---|---|
| 2026-09-20 06:02:59 | 2026-09-20 06:12:45 |
| 2026-09-20 06:14:21 | 2026-09-20 13:48:19 |
| 2026-09-20 15:34:21 | 2026-09-21 04:37:15 |
| 2026-09-23 16:25:21 | 2026-09-23 22:13:46 |
| 2026-10-10 03:06:43 | 2026-10-10 06:42:12 |
| 2026-10-10 16:03:33 | 2026-10-10 21:08:09 |
| 2026-10-10 23:57:58 | 2026-10-11 06:22:53 |
| 2026-10-11 20:19:02 | 2026-10-12 00:07:59 |
| 2026-10-16 01:55:53 | 2026-10-16 04:23:30 |
| 2026-10-16 16:36:38 | 2026-10-16 21:17:32 |

No `UpdateNamespace` appears since `CreateNamespace` at 2026-09-20 06:00:44, so `logExports` is the
configuration the namespace was born with.

What the two tables say together:

- **The `default` stream carries the namespace's own `rdsdb` sessions, and only while no workgroup
  exists.** One `[local]` session every ~12 s, about 29,000 records a day. A run starts about a day after
  a delete (26.7 h after 2026-09-23 22:13:46, 23.3 h after 2026-10-12 00:07:59) and stops two minutes
  after a create (03:09:06 against 03:06:43 on 2026-10-10, 01:58:00 against 01:55:53 on 2026-10-16). At
  21:46Z today, 24.5 h after the last delete, it had not resumed. The run of 2026-09-23 05:50 → 06:25
  fits neither edge.
- **While a workgroup exists, nothing reaches any group after 2026-09-21 05:43:33**: no user record and
  no `rdsdb` record, across seven lifetimes and every session of 2026-10-10 and 2026-10-16, both doors
  included. So the export did not stop on 2026-10-10 at 03:09:06. It carries nothing while there is
  compute, which is all of the time a user can reach the database.
- **User sessions reached the groups once, 2026-09-21 03:00:23 → 03:23:32.** `connectionlog` holds 180
  records of `dbadmin` sessions through the Data API (password authentication from `127.0.0.1`,
  `application_name` *Amazon Redshift Data API - <statement id>*, databases `dev`, `sandbox` and
  `warehouse`), and `useractivitylog` holds their 108 statements, for example
  `select usename, usesuper, usecreatedb from pg_user order by 1` and `select role_name from svv_roles
  order by 1`. So the Data API path can be logged, which answers
  [5b](../plan/stages/stage-05b-redshift-serverless.md) 6.1's open half — and mostly was not.
  CloudTrail holds 268 `redshift-data` `ExecuteStatement` calls by the infrastructure user over those
  two days. Matched by statement id, which the Data API writes into `application_name`, 36 are in the
  groups, called between 2026-09-21 02:59:53 and 03:23:32, and 232 are not: 231 on 2026-09-20 between
  06:18:01, after that day's window closed at 06:16:11, and 17:22:05, and one at 2026-09-21 02:59:18.
- **`AUDITMARKER20260920` is in no record of the window** (Insights, 0 matched). Every Data API call of
  2026-09-20 ran after 06:18:01, so the marker ran outside the only window that day.

The three groups keep 30 days, so the 2026-09-20 and 2026-09-21 records leave them on 2026-10-20 and
2026-10-21. After that the groups hold no user record at all, and nothing in them shows that one was
ever written.

### The reading of 2026-10-10 was a sampling artifact (inference)

The entries of 2026-10-10 counted **155 connection records**, every one `rdsdb`'s, and an internal
heartbeat every ~2h25m. The group held 444,502 records then (the runs above that end on or before
2026-10-10 03:09:06), and 444,502 over 155 is 2,868 records apart, which at the measured ~1,207 records
an hour is 2 h 23 min. A `FilterLogEvents` page holds at most 1 MB, which these records fill at roughly
2,500 to 3,000 a page. So the 155 records at a ~2h25m cadence fit one record per response page. This is
an inference from the arithmetic; the command that produced the 155 is not in this log. Read that way,
the 180 `dbadmin` records of 2026-09-21 sit inside the first pages and were never seen, and the cadence
was the pager's.

### What the re-read changes

- `EXC-16` is rewritten in `docs/AWS_STATE.md`: an export that carries nothing while compute exists,
  rather than one that stopped on a date.
- [Stage 11](../plan/stages/stage-11-dlp.md) still must not rest its DLP feed on these groups, now
  because the measured window of user activity is 23 minutes in a month.
- 3.6 and verification ix are restated, and `docs/plan/lessons.md`'s bullet on these groups is
  corrected.
- Owed: the mechanism, unread. AWS's documentation describes the export, not this behaviour, and the
  configuration did not change.

### Verification xv — CloudTrail names the person on every door

`lookup-events` for `GetCredentials` since 2026-09-19: 148 events from `redshift-serverless`, between
2026-10-10 03:43:19 and 2026-10-16 19:48:54.

| Caller role | Session name | Calls | Door | `dbName` |
|---|---|---|---|---|
| the access role | `<Identity Center user id>@<environment id>` | 10 | public addresses | `dev` |
| the access role | the same | 128 | `sqlworkbench.amazonaws.com` | none (`durationSeconds: 3600`) |
| the project role | `SageMaker` | 5 | the proxy (`Boto3/1.43.92`, the house image's environment) | `sandbox` |
| the project role | `SageMaker` | 2 | `vpce-01b97415541ae0c2d` (`Boto3/1.43.75`, AWS's image) | `sandbox` |
| the access role | `redshift-per-project` | 1 | the proxy, 2026-10-10 20:25:53 | `sandbox` |
| the access role | `<Identity Center user id>@<environment id>` | 2 | public, 2026-10-15 03:02:16 and 04:42:39, `ResourceNotFoundException` | none |

**All 148 carry the same `sessionContext.sourceIdentity`**, one value: the data scientist's Identity
Center user id, the same id the portal's session names begin with. The chained `redshift-per-project`
session carries it although §J's `assume_role` passes no `SourceIdentity`: SMUS sets it on the space's
session of the project role, and it follows that session into the chain, which the access role's trust
statement `TheSessionCarriesTheUsersIdentity` admits (`sts:SetSourceIdentity` from the project role,
`terraform-live/sandbox/warehouse/iam.tf`). So the person is named on the notebook door too, and
decision 8a's cost is in-database attribution alone (`IAMR:<project role name>`), not the trail's.

Two more readings ride on the same events:

- **The connection names database `dev`**: the portal's own ten calls carry `dbName: dev`, which is
  what `EXC-17`'s dropdown offered. This is a reading from the trail, not from the connection object,
  which only a project member can read.
- **The two refused calls of 2026-10-15** are the portal asking for a session while the `[E]` workgroup
  did not exist (it was created 2026-10-16 01:55:53): `ResourceNotFoundException`, the shape a
  connection to a destroyed workgroup takes.

### Step 5.4 and verification viii — the expected refusal is an explicit deny

`terraform-live/identity/sso/policies-data-scientists.tf` carries `DenyMintingARedshiftDatabaseSession`,
an explicit `Deny` on `redshift-serverless:GetCredentials` and the `redshift-data:` statement calls,
written at 5b. So the persona's refusal is an explicit deny in an identity-based policy, not the
implicit one 5.4 expected. The stage text is corrected; the live call is still the user's.

## 2026-10-17 — amendment: 2026-10-10 burned 24,359 RPU-seconds, not 100

*Written by Claude, from `ComputeSeconds` by the hour (`Workgroup=awsds-sandbox-warehouse`, as
`awsds-infra-sandbox-1`), read the evening the user found the free trial active. It amends the entry
of 2026-10-10 headed "3.3 done: the project wrote a table", whose "Day's burn for the whole session:
100 RPU-seconds = 0.0100 USD" stays as written.*

| UTC, 2026-10-10 | RPU-seconds |
|---|---|
| 03:00 → 06:59, the morning session | 109 |
| 16:00 | 9,521 |
| 17:00 | 966 |
| 18:00 | 13,733 |
| 20:00 | 30 |
| **the day** | **24,359 = 6.7664 RPU-hours = 2.44 USD** |

The 100 was right for the session it named and was carried forward as the day's. The afternoon's
sessions, 3.3 over `5439` and decision 8a's measurement among them, burned 24,220, and the hour from
18:00Z ran at about 3.8 RPU sustained, which only a query running most of that hour produces. Which
statement it was is not readable from the metric. The free trial absorbed all of it
([5b's log](log-stage-05b-redshift-serverless.md), 2026-10-17), so verification xii reads this figure
and not the bill until 2026-12-19.

## 2026-10-18 — the connection object is readable, its lineage sync is on, and 0.4's API half

*Written by Claude, session "Stages 5b and 6h: warehouse readings and text", with the environment down
and no apply. Every reading is Claude's own, as `awsds-infra-sandbox-1` (account `<Sandbox Account 1>`,
permission set `InfrastructureAccess`), except the project-membership events, read as
`awsds-infra-data` (account `<Data Governance Account>`, the same permission set) from the domain
account's trail. All reads; the DataZone API model is the one the laptop's CLI carries, 2.37.12.*

### `list-connections` answers, and a group explains why

`datazone list-connections` answers this identity in both Sandbox projects: `eighth-experimentation`
holds eleven connections, `redshift-serverless.redshift` among them, and `test-experimentation` nine,
none of type `REDSHIFT`. It was refused three times before (2026-09-21, twice on 2026-10-10), and D41
records it answering on 2026-10-15.

The domain account's trail holds two `CreateProjectMembership` calls in the window, both by the domain
execution role, which is how the portal's acts reach the API:

| UTC, 2026-10-15 | Project | Member | Designation |
|---|---|---|---|
| 06:15:15 | `test-experimentation` | a DataZone group profile | `PROJECT_CONTRIBUTOR` |
| 06:15:45 | `eighth-experimentation` | the same group | `PROJECT_CONTRIBUTOR` |

The group's name is not readable to this identity: `GetGroupProfile` is refused by IAM, and
`search-group-profiles` lists it with no name. Each project's other members are its owner, the data
scientist, and its own project role. So that `InfrastructureAccess` reaches the projects through this
group is an inference from the timing, the only membership change between the last refusal and the
first answer.

### The connection, field by field

`get-connection` on `redshift-serverless.redshift`:

| Field | Value |
|---|---|
| type, scope | `REDSHIFT`, `PROJECT` |
| `environmentUserRole` | the project role |
| access role | `awsds-sandbox-warehouse-access-<project>`, the one `sandbox/warehouse/` authors |
| host, port, protocol | the workgroup's own host, `5439`, `JDBC` |
| `databaseName` | **`dev`**, as the trail's `dbName` said on 2026-10-17; `jdbcUrl` and `jdbcIamUrl` end in `/dev` |
| `redshiftTempDir` | `s3://awsds-sandbox-smus-projects/<domain>/<project>/dev/redshift-tmp/` |
| `status` | `READY` |
| `lineageSync` | **`enabled: true`**, schedule `cron(43 3 * * ? *)`, a lineage job of its own |

**The form of 2026-09-21 showed no `lineageSync` toggle, and the object it wrote has the sync on.**
`list-job-runs` on its job: eight runs, one a day from 2026-10-11 to 2026-10-18, each created at
03:44:44Z and each `FAILED`, with no error text; `get-job-run` answers `ResourceNotFoundException` for
every one of their ids. CloudTrail holds no `GetCredentials` at those times on any of the eight days,
including 2026-10-16, when a workgroup existed from 01:55:53 to 04:23:30. The calls at 03:43:19 and
03:44:35 on 2026-10-10 are the portal's own, with `dbName: dev`, before the first run. So the sync has
minted no database session and cost nothing; the day a run succeeds it is a scheduled query on the
warehouse's meter.

**Decision 3 is re-opened, and it is the user's.** Switching the sync off is an `UpdateConnection` by a
project member; keeping it means naming its cost. `EXC-17` is rewritten around the object rather than
around its unreadability.

### `WH-9` reads the connection

`./aws/warehouse.py` lists each admitted project's `REDSHIFT` connections, reads each one and its
lineage job's runs, and compares the workgroup, the host and the access role with what
`sandbox/warehouse/` authors. It fails on a foreign access role or on a lineage run that completed,
and notes a refused `list-connections` or a sync that is on with no run completed. Every branch was
called with fabricated connections before the live run, as `WH-15`'s were:

| Case | Verdict |
|---|---|
| `list-connections` refused | note |
| no Redshift connection in the project | note |
| the authored workgroup and access role, sync off | pass |
| another access role | fail |
| sync on, eight runs failed | note |
| sync on, a run succeeded | fail |
| sync on, runs unreadable | note |
| Production | note: no project is admitted outside Sandbox |

Live, 2026-10-18: **`note`**, *redshift-serverless.redshift (database dev): lineageSync ENABLED on
cron(43 3 * * ? *), 8 run(s), none completed*.

### 0.4 and verification xi — the API half

Nothing at the domain level governs who creates a connection. Of DataZone's fourteen authorization
policy types, the `--policy-type` values `list-policy-grants` accepts, none names a connection;
`CreateDomain`, `UpdateDomain` and `CreateProjectProfile` carry no connection setting; and
`CreateConnection` takes a `scope` of `DOMAIN` or `PROJECT`. 6f 1.1 read the policy grants that do
exist on the root domain unit. A project owner created this connection; the user guide does not say
whether a contributor may, and that is the portal half, the user's.

### A second project exists

`test-experimentation` (`4gqfau9xuo6e4w`) was created 2026-10-15 06:05:18Z, D41's `test` project, and
is in no map: it holds no `REDSHIFT` connection, and the warehouse's tag names the first project only.
So 5.1 and 5.2b can be run from it with the compute up, and decision 8 is live.

### Validation 2-4, with the compute down

| Instrument | Result |
|---|---|
| `./aws/studio.py` | `US-8` pass: *all 6 blueprint-provisioned role(s) bounded*. 16 pass, 2 notes; exit 1 only because five persona profiles hold no session |
| `./aws/datalake.py` | `DL-5` and `DL-6` pass in both readings. 24 pass, 4 notes; exit 1 for the same profiles |
| `./aws/warehouse.py`, without `--sql` | exit 0; Sandbox 7 pass, 9 notes, `WH-9` among the notes; Production 2 pass, 14 notes |

`make check` is in the change that adds this entry.

### The notebook door and an open transaction

The 60-minute plateau of 2026-10-10, 17:57 to 18:56Z, began two minutes after a direct notebook
session's `GetCredentials` and ended on no call, the length of the idle-session timeout (5b log, this
date). The driver opens a transaction at the first statement, reads included (§J), and AWS bills an open
transaction, so §J now says to end a cell's work with `commit()` or `rollback()` or to close the
connection. Which session held the compute is not readable now.

## 2026-10-18 — amendment: the group is Sandbox's `InfrastructureAccess` role

*Written by Claude, session "Stages 5b and 6h: warehouse readings and text", after the sessions "Stage
6f: catalog readings and text" and "Stage 8: readings, NO_PROXY proposal, text fixes" reported the same
group. The readings below are this session's own. It amends the entry above, whose "an inference from the
timing" stays as written.*

- `get-group-profile` on the group added on 2026-10-15 answers `awsds-infra-data` (account
  `<Data Governance Account>`) and is refused to `awsds-infra-sandbox-1`. Its `rolePrincipalArn` is an
  `AWSReservedSSO_InfrastructureAccess_<suffix>` role, and compared without printing either: the role's
  account is `<Sandbox Account 1>` and its name is the role `awsds-infra-sandbox-1` signs in as, not Data
  Governance's.
- `list-connections` on `eighth-experimentation` as `awsds-infra-data`: *"User is not permitted to
  perform operation: ListConnections"*.

So the cause is read, not inferred: Sandbox's `InfrastructureAccess` role is a `PROJECT_CONTRIBUTOR` of
both Sandbox projects, through a group profile, since 2026-10-15 06:15Z, and Data Governance's is still
in no project. The stage file, `EXC-17`, the runbook and `WH-9`'s comment name the role.

## 2026-10-18 — 5.3 and 5.4 by the policy simulator, and what AWS's project policy grants on the warehouse

*Written by Claude, in the task `stages-06fgh-readings` the orchestrating session ran on the user's
approval of 2026-10-18, with the environment down and no apply. Every reading is Claude's own, as
`awsds-infra-sandbox-1` (account `<Sandbox Account 1>`, permission set `InfrastructureAccess`), and, for
the permission set's own document, `awsds-infra-identity` (`<Identity Account>`, the same permission
set). All reads: `iam simulate-principal-policy`, `iam get-role`, `list-role-tags`, `get-policy-version`
and `get-role-policy`, `sso-admin` reads, `redshift-serverless get-namespace` and
`list-tags-for-resource`, `secretsmanager describe-secret` and `get-resource-policy`. Account ids are
replaced by the account's name.*

### The method, and what a verdict covers

- **The context of every call**: `aws:RequestedRegion=us-west-2`, without which the Control Tower Region
  ceiling reads as an explicit deny (`lessons.md`'s platform list), and `aws:PrincipalArn`; on the project
  roles, each role tag as `aws:PrincipalTag/<key>`; on a workgroup, `aws:ResourceTag/AmazonDataZoneProject`
  = `avhvbqn37ty7m8`, the tag layer 1 puts on it; on the admin secret, its three tags as
  `aws:ResourceTag/<key>`. The workgroup is `[E]` and was down, so its ARN carries a made-up id; every
  policy on the path wildcards the id.
- **What the simulator evaluates** (the IAM user guide's simulator page, read the same day): the identity
  policies, the permissions boundary and the SCPs in scope, condition keys included, the SCPs' verdict as
  one boolean, `AllowedByOrganizations`, that names no statement; no RCP. It reads no session tag and no
  KMS key policy, and a role's simulation takes a resource policy only with an IAM user as caller. The
  admin secret has no resource policy: `get-resource-policy` returns its ARN and name and no policy.
- **When the organization denies, the simulator names no identity statement**: the persona's
  `GetCredentials` without the Region key read `explicitDeny`, organizations `false`, nothing matched;
  with the key, the inline policy's deny matched.

### 5.3 — the project's two roles against the warehouse's administration

| Principal | Action | Resource | Decision | Organizations | Boundary | Statement matched |
|---|---|---|---|---|---|---|
| project role | `redshift-serverless:UpdateWorkgroup` | the workgroup | `explicitDeny` | `false` | not reported | none |
| project role | `redshift-serverless:DeleteUsageLimit` | `*` | `explicitDeny` | `false` | not reported | none |
| project role | `secretsmanager:GetSecretValue` | the admin secret | `implicitDeny` | `true` | `true` | none |
| project role | `redshift-serverless:GetCredentials`, the control | the workgroup | `allowed` | `true` | `true` | `MintADatabaseSessionOnThisAccountsWarehouse`; `SageMakerStudioProjectUserRolePolicy`'s `ComputeCredentials` |
| access role | `UpdateWorkgroup` | the workgroup | `explicitDeny` | `false` | none attached | none |
| access role | `DeleteUsageLimit` | `*` | `explicitDeny` | `false` | none attached | none |
| access role | `GetSecretValue` | the admin secret | `implicitDeny` | `true` | none attached | none |
| access role | `GetCredentials`, the control | the workgroup | `allowed` | `true` | none attached | `MintADatabaseSessionOnThisAccountsWarehouse` |

The project role is `datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c` under
`awsds-sandbox-project-boundary` v2; the access role is `awsds-sandbox-warehouse-access-avhvbqn37ty7m8`,
with no boundary. `UpdateWorkgroup` takes the `workgroup` resource type and `DeleteUsageLimit` none, so
the second runs on `*` (the Service Authorization Reference for Redshift Serverless, read the same day).
`GetSecretValue` with `aws:ResourceAccount` and `aws:PrincipalAccount` added read `implicitDeny` again.

**Which SCP denies, read by moving the principal's ARN alone:**

| Simulated role | `aws:PrincipalArn` in the context | `UpdateWorkgroup` | `DeleteUsageLimit` |
|---|---|---|---|
| project role | the `InfrastructureAccess` role's | `implicitDeny`, organizations `true`, boundary `true`, nothing matched | the same |
| `AWSReservedSSO_InfrastructureAccess_59e5b26af457128d` | its own | `allowed`, `AdministratorAccess` | `allowed`, `AdministratorAccess` |
| the same | none | `allowed`, organizations `true` | not run |
| the same | the project role's | `explicitDeny`, organizations `false` | `explicitDeny`, organizations `false` |

`DenyRedshiftCostGuardTamperingExceptInfrastructure` is the only statement in this repository's SCPs on
Sandbox's path that names either action, and it is conditioned on `aws:PrincipalArn`, so the
organization's deny is that statement; the project role's own policies grant neither action. The
simulator used the `aws:PrincipalArn` the context gave, and with none it evaluated the SCP as if the key
carried the role's own ARN, since an absent key makes `ArnNotLike` true and the deny would apply. The
page's list of keys the simulator populates does not name `aws:PrincipalArn`.

### 5.4 — the persona

`AWSReservedSSO_DataScientistAccess_37932702010107f8` in `<Sandbox Account 1>`. Its inline policy equals
the permission set's in `<Identity Account>` (`sso-admin get-inline-policy-for-permission-set`, 21
statements), beside `CloudWatchLogsReadOnlyAccess` v12 and `awsds-org-project-storage-vending` v1.

| Action | Decision | Organizations | Statement matched (inline policy, line 1) |
|---|---|---|---|
| `redshift-serverless:GetCredentials` | `explicitDeny` | `true` | columns 4931-5235, `DenyMintingARedshiftDatabaseSession` |
| `redshift-data:ExecuteStatement` | `explicitDeny` | `true` | the same columns |
| `redshift-serverless:GetWorkgroup`, the control | `allowed` | `true` | columns 4625-4931, `ReadRedshiftServerlessStatus` |

The stored policy is one line: re-minified in its stored order, `ReadRedshiftServerlessStatus` spans
columns 4626-4930 and `DenyMintingARedshiftDatabaseSession` 4932-5234, one column inside each simulated
span. The refusal's wording, verification viii, is the persona's real call.

### What `SageMakerStudioProjectUserRolePolicy` v75 grants on the warehouse

Both Sandbox project roles carry it. Each statement below was matched by its column span in the stored
one-line document, the persona's method:

| Statement | Grants | Condition | Simulated |
|---|---|---|---|
| `ComputeCredentials` | `redshift-serverless:GetCredentials`, with EMR and provisioned-cluster calls, on `*` | the resource's `AmazonDataZoneProject` equals the caller's | `allowed` for the admitted project's `GetCredentials` |
| `RedshiftDataActions` | `redshift-data:ExecuteStatement`, `BatchExecuteStatement`, `DescribeTable`, `ListDatabases`, `ListSchemas`, `ListTables`, on `*` | the same | admitted project `allowed`; `test-experimentation` `implicitDeny`; an untagged workgroup `implicitDeny` for both |
| `RssCreds` | `GetCredentials` on any workgroup in any account | `aws:ViaAWSService` true and `aws:CalledVia` naming `redshift-data.amazonaws.com` or `sqlworkbench.amazonaws.com` | `allowed` for `test-experimentation` on the first project's workgroup, through `sqlworkbench` |
| `ExistingRedshiftCompute` | `GetCredentials`, the Data API, `GetWorkgroup`, `GetNamespace`, `ListTagsForResource` and provisioned-cluster calls, on `*` | `for-use-with-all-datazone-projects=true` and no `AmazonDataZoneEnvironment` tag | `allowed` for `test-experimentation`'s `GetCredentials` and `ExecuteStatement` |
| `AllowGetSecretForRedShift` | `secretsmanager:GetSecretValue`, `PutSecretValue` on any secret | the secret's `AmazonDataZoneProject` equals the caller's, same account | the admin secret given that tag: `allowed` for the admitted project |
| `DataConnectionAllProjectResources` | `GetSecretValue`, `PutSecretValue`, `glue:GetConnections` on `*` | `for-use-with-all-datazone-projects=true` | the admin secret given that tag: `allowed` for `test-experimentation` |

The same policy grants `sqlworkbench:CreateConnection`, `DriverExecute` and eleven more query-editor
actions on `*` with no condition (`SQLWorkBench`), and no `secretsmanager:TagResource`. The namespace
carries `AmazonDataZoneProject=avhvbqn37ty7m8` among its tags; the Redshift-managed admin secret carries
only `aws:secretsmanager:owningService`, `aws:redshift-serverless:namespaceArn` and `Redshift`, rotation
on, next rotation 2026-10-20 01:59:59Z (`EXC-13`).

What the readings change in the stage file: 2.2, whose Data API path AWS's policy grants; verification
i's `redshift-data:` clause; 5.1's IAM half; and decision 8's argument for (a), whose layer 2 the wide tag
grants to every project.

## 2026-10-21 — `SMUS.md` and the runbook brought to the 2026-10-18 readings on 2026-10-20 (PR #217), recorded

*Claude's sitting, no AWS call: the offline task of the orchestrating session "Stage 18 checklist" that
opened PR #217 (merged 2026-10-20T21:52:20Z) carried this log's entries of 2026-10-18 into the documents
of steps 6.1 and 6.3. It wrote no entry, under the rule of that day; this one is written on 2026-10-21
from the PR's body and diff, with no AWS call either. The PR's 5b half is recorded in
[the 5b log](log-stage-05b-redshift-serverless.md), the entry of the same date.*

- **[Claude] [`docs/SMUS.md`](../SMUS.md) §Connections** (6.3): the Redshift row says `WH-9` reads the
  connection object, which DataZone answers to Sandbox's `InfrastructureAccess` role since its contributor
  membership of 2026-10-15, where it said no instrument reads it. The `lineageSync` paragraph says the
  form's connection has the sync enabled and every run to 2026-10-18 failed, where it said the sync stays
  off, and leaves decision 3 to the user. Layer 1's item no longer credits layer 2 with the requirement's
  grain, and layer 2's says it is per project on the access role alone, AWS's
  `SageMakerStudioProjectUserRolePolicy` v75 giving the project role its own reach.
- **[Claude] [`runbooks/redshift-connection.md`](../plan/runbooks/redshift-connection.md) §O** (6.1):
  layer 2's row names one policy on the project role and on its access role, v75 beside it on the project
  role, and the grain per project on the access role alone. No decision 8 option is taken.

## 2026-10-21 — decision 8's layer 2 brought to the v75 reading on 2026-10-20 (PR #224), recorded

*Claude's sitting, no AWS call: the task session the orchestrating session "Stage 18 checklist" started
for Stages 5b and 6h opened PR #224 (merged 2026-10-20T22:20:41Z), whose 6h half is decision 8's text and
the access role's rows in `sandbox/warehouse/`'s README. It wrote no 6h entry, under the rule of that
day; this one is written on 2026-10-21 by the orchestrating session from the PR's body and diff, with no
AWS call either. The PR's `EXC-13` reading is in [the 5b log](log-stage-05b-redshift-serverless.md), the
entry of 2026-10-20.*

- **[Claude] Decision 8, layer 2** ([`stage-06h`](../plan/stages/stage-06h-redshift-connection.md)): the
  options' lead-in and the recommendation called layers 2 and 3 "per project role" and "genuinely
  per-project gates", against the v75 reading of 2026-10-18 further down the same paragraph. Both now say
  layer 2 is per project on the access role alone, and the recommendation's gates are the schema `GRANT`
  on every door and the access role on the Data page alone. Of the two lead-ins that pointed at the old
  argument, "Under (a) the argument's layer 2 does not hold" now reads "Under (a) the project role's layer
  2 is not per project", and "The recommendation stands as (a), on a narrower argument" is gone. The
  recommendation stays (a); no option is taken, and decision 8 stays the user's.
- **[Claude] The access role's rows** in
  [`sandbox/warehouse/README.md`](../../terraform-live/sandbox/warehouse/README.md): one row each for
  `aws_iam_role.project_access`, `aws_iam_role_policy_attachment.project_access_warehouse`,
  `aws_iam_policy.project_access_portal` and that policy's attachment, and layer 2's row names its
  `sts:AssumeRole`. The `projects` comment in `variables.tf` names the access role; only the comment
  changed. PR #224's body reports the role's policies read in AWS, the slice's two policies with no inline
  policy and no boundary, without the time, the identity or the commands; no log holds that reading.

## 2026-11-17 — decisions 8 and 3 and the connection's database taken on cards, with no AWS call

*Claude's sitting in a cloud session of the user's Claude project, no AWS call: the review of the plan's
open decisions the user asked for at 22:01 UTC, one card per decision under the user's default of
21:50 UTC (the path AWS suggests), recorded by pull request #317. Times are UTC.*

- **[user] Decision 8**, at 22:27, on the card *"Como admitir um segundo projeto no warehouse do
  Sandbox?"*: *"Tag ampla (caminho da AWS)"*, (a).
- **[user] Decision 3**, at 22:28, on the card *"Manter o lineageSync diário da conexão Redshift do
  Sandbox?"*: *"Desligar"*, against the keep recommended.
- **[user] The connection's database**, at 22:30, on the card *"Trocar o banco dev da conexão Redshift do
  Sandbox por sandbox?"*: *"Mudar para sandbox na mesma chamada"*. **[Claude]** One `UpdateConnection` by
  a project member carries both, every field passed (Lesson 60); the waiting list holds it as the user's
  act, and `WH-9` and `EXC-17` change with it.

## 2026-11-18 — decision 8 (a)'s switch written and planned, not applied

*Claude, a subagent of the orchestrating session, in a worktree of its own, on the laptop with nothing up;
the orchestrating session reviewed the diff, pushed the branch and opened the pull request. The
infrastructure user, permission set `InfrastructureAccess`, through `awsds-infra-sandbox-1` and
`awsds-infra-prod` for the instrument. Plans and reads only. Times are UTC.*

- **[Claude] The code** (branch `claude/plano-estagios-execucao-5f64d8-warehouse-switches`, commit
  `d9560cef`): `sandbox/warehouse/`'s `all_projects_tag_enabled`, default false, writes
  `for-use-with-all-datazone-projects=true` on the namespace and, through the output `all_projects_tag`, on
  the workgroup at `sandbox/warehouse-compute/`'s next apply; `projects` takes a second entry only beside it;
  `AmazonDataZoneProject` is written only while the map holds exactly one entry. `./aws/warehouse.py`'s
  `WH-7` expects, under the wide tag, `true` on every object that exists, the project tag for a map of one
  and absent otherwise, and neither tag on the admin secret (`INV-20`); Production fails on either tag.
- **[Claude] The plans**: `sandbox/warehouse/` from `main` at `df49898b`, 16:29:52, and from the branch with
  the switch off, 16:55:04, each *"No changes. Your infrastructure matches the configuration."*; the down
  `sandbox/warehouse-compute/` reads *"Plan: 2 to add, 0 to change, 0 to destroy."* from both trees, the
  saved plans' `resource_changes` and `output_changes` identical address by address. With
  `-var all_projects_tag_enabled=true`, 16:41:49: *"Plan: 0 to add, 1 to change, 0 to destroy."*, the
  namespace's `tags` gaining the wide tag beside `AmazonDataZoneProject`. A two-entry map with the switch off,
  16:43:26: *"Error: Invalid value for variable"*; with it on, 16:43:45: *"Plan: 7 to add, 2 to change, 0 to
  destroy."*, the second project's resources and the namespace's tags without the project tag.
- **[Claude] The instrument**: `./aws/warehouse.py` on both profiles from `main` (16:31:34) and from the
  branch (16:51:41), each exit 0; the 34 check rows (14 pass, 20 note, 0 fail) byte-identical, the report
  differing in one rewritten sentence. `WH-7`'s new branches passed 15 synthetic cases. `describe-secret` on
  the admin secret, 16:59:04: the service's three tags alone (`INV-20`).
- **[Claude] The gates**: `ruff check` and `ruff format --check` clean, `make check` *"check: OK"*,
  `pre-commit run --files` on the 13 files passing.
- **[Claude] The pull request**: [#323](https://github.com/felipenoris/AWS-DataScience/pull/323), mergeable
  before the warehouse sitting since the switch off plans `No changes`; the sitting applies from `main`
  (Lesson 79), 5.1 before the switch and 5.2b after. Per sitting or standing joins the waiting list's
  decisions.

## 2026-11-19 — decision 3 done: one `UpdateConnection`, `lineageSync` off and database `sandbox`

*Claude, in a session the orchestrating session started for this decision, in a worktree of its own, on the
laptop with nothing up. The infrastructure user, permission set `InfrastructureAccess`, through
`awsds-infra-sandbox-1` (account `Sandbox`) and `awsds-infra-data` (account `Data Governance`). One write,
on the user's word in this session's chat; every other call a read. The DataZone model is the one the
laptop's CLI 2.37.12 carries. Times are UTC.*

- **[Claude] The connection**, `get-connection` at 02:08:58: `redshift-serverless.redshift`, id
  `axsiuoykrswosw`, in `eighth-experimentation`, the one `EXC-17` names. Database `dev`, `jdbcUrl` and
  `jdbcIamUrl` ending `/dev`; the authored access role; workgroup `awsds-sandbox-warehouse`, its host and
  port `5439`; `lineageSync` enabled on `cron(43 3 * * ? *)`, job `ayya3b95j0zvo0`; status `READY`; an empty
  `description`; no `credentials` and no `configurations`. `list-job-runs` at 02:11:51: 39 runs, one a day
  from 2026-10-11 to 2026-11-18, each created at 03:44:44 and each `FAILED`. `GetWorkgroup` at the same
  time: *"Serverless workgroup awsds-sandbox-warehouse not found."*; the namespace `AVAILABLE`.
- **[Claude] The domain's RAM share**, as `awsds-infra-data` at 02:10:18: version 10 of
  `AWSRAMPermissionsAmazonDatazoneDomainExtendedServiceAccess`. `ram get-permission` names
  `datazone:UpdateConnection` in versions 10, 11, 12 and 13, beside `CreateConnection`, `DeleteConnection`,
  `GetConnection` and `ListConnections`; version 13 is version 12 plus `GetSystemTableExportConfiguration`
  and the default since 2026-11-16 21:08:23, every earlier version `UNATTACHABLE` (read 02:17:48). The call
  was held until the Stage 19 session's move of the share, to version 13 at 02:20:30 on the user's word in
  its chat; read here at 02:21:41: version 13, `defaultVersion` true.
- **[Claude] The command**: the reading turned by `jq` into a `--cli-input-json` file, in the procedure
  that reads it (Lesson 61), now [`redshift-connection.md`](../plan/runbooks/redshift-connection.md) §P step
  4a. The model declares the call `PATCH` on `ConnectionPropertiesPatch`. The file passes every field the
  update takes and the object has (Lesson 60): `awsLocation`'s access role, account and Region,
  `storage.workgroupName`, `host`, `port`, `databaseName` `sandbox`, and `lineageSync` with `enabled` false
  and the schedule. Left out: the empty `description`, under the update's minimum of one character; the
  absent `credentials` and `configurations`; the read-only `jdbcUrl`, `jdbcIamUrl`, `redshiftTempDir`,
  `status` and `lineageJobId`. At 02:21:44 the connection read identical to 02:08:58 and the file
  regenerated byte-identical.
- **[user]** *"Autorizo o updateconnection"*, in this session's chat, after the command was shown. The
  retry with database `dev`, decision 3's fallback, was not authorized and was not needed.
- **[Claude] The other sessions told** at 02:21 to 02:22: Stage 20 8.3, Stage 17 9.5 and 10.4, Stage 19.
- **[Claude] `update-connection`**, 02:22:19 to 02:22:20: exit 0, nothing on stderr. The response:
  `databaseName` `sandbox`, `jdbcUrl` and `jdbcIamUrl` ending `/sandbox`, `lineageSync` `enabled: false` with
  the schedule `cron(43 3 * * ? *)` and the job `ayya3b95j0zvo0`, status `READY`.
- **[Claude] Read back**, `get-connection` at 02:22:55: four fields differ from 02:08:58, `databaseName`,
  `jdbcUrl`, `jdbcIamUrl` and `lineageSync.enabled`, and every other field is identical, `redshiftTempDir`
  among them; its `dev` segment is the environment's stage, the suffix of each project's Glue network
  connections. `list-job-runs` at 02:22:57: the same 39 runs, all `FAILED`. No Glue connection mirrors the
  DataZone one: Sandbox's Glue holds twelve `NETWORK` connections, two per project (02:23:17).
- **[Claude] The trail**, at 02:26:56: one `UpdateConnection` at 02:22:20 in each account's trail,
  Sandbox's naming the `AWSReservedSSO_InfrastructureAccess_<suffix>` role, no `errorCode`, the request
  parameters the file's.
- **[Claude] What no AWS page states**: DataZone accepted a contributor's `UpdateConnection` where it
  refused the same contributor `UpdateProject` on 2026-11-18 (`SUP-157`, read again), and accepted the
  update while the workgroup it names did not exist (`SUP-387`). `SUP-207` and `SUP-208` gain the readings.
- **[Claude] `WH-9`**: `./aws/warehouse.py` without `--sql` at 02:23:52, exit 0, before the code change:
  `pass`, *"redshift-serverless.redshift (database sandbox, lineageSync off): the authored workgroup and
  access role"*; 15 pass, 19 note, 0 fail, where 2026-11-18 read 14, 20 and 0. The rule now fails on an
  enabled sync, whether or not a run completed, and on a database other than `sandbox`; a refused
  `list-connections` stays a note. Fourteen cases against the live facts at 02:30:00, the live object and
  thirteen fabricated readings, each judged as expected; the live run at 02:30:20, exit 0, `pass` again
  and the same counts. `ruff check` and `ruff format --check` clean.
- **[Claude] Written**: this stage's decision 3, step 3.2, 6.4, the risk on `lineageSync` and the `Status`
  row; §P's step 4 and its new step 4a, §G and §V's `WH-9` row in the runbook; `EXC-17`; `SUP-157`,
  `SUP-207`, `SUP-208` and `SUP-387`; `docs/SMUS.md`'s two paragraphs on the sync; the waiting list's row removed and
  its warehouse sitting brought to the change; `promotion.md` §N.6 item 9; Stage 21's three sentences on
  the connection. Owed: the Query editor's first session opening on `sandbox`, which needs the workgroup
  (§N.6 item 9).

## 2026-11-19 — the lineage job after decision 3: no run at 03:43

*Claude, in the session of decision 3, by a background read after its branch merged, as the
infrastructure user, permission set `InfrastructureAccess`, through `awsds-infra-sandbox-1` (account
`Sandbox`). Reads only. Written into this log by the orchestrating session from that session's note, its
branch being merged. Times are UTC.*

- **[Claude] `list-job-runs`** on `ayya3b95j0zvo0` at 03:50:00: exit 0, 39 runs, each `FAILED`, the newest
  created 2026-11-18 at 03:44:44; the list identical to 02:22:57's. No run on 2026-11-19, the first day
  without one since 2026-10-11.
- **[Claude] `get-connection`** at 03:50:02: identical to 02:22:55's, database `sandbox`, `lineageSync`
  `enabled: false` with `cron(43 3 * * ? *)` and the job kept, `READY`.
- **[Claude] The verdict**: `enabled: false` stops the runs, while the schedule and the job stay on the
  object. `EXC-17` needs no change, its 39 runs to 2026-11-18 being what the reading shows; `SUP-207`
  gains the reading. `WH-9` reads the runs only while the sync is on, so this reading is the one that shows
  none.

## 2026-11-19 — the warehouse sitting's pre-flight, with nothing up

*Claude, in the pre-flight session of the Sandbox warehouse sitting started by the orchestrating session,
as the infrastructure user, permission set `InfrastructureAccess`, through `awsds-infra-sandbox-1`
(account Sandbox Account 1). Reads and plans only, no apply and no AWS write. Times are UTC.*

- **[Claude] `sandbox/warehouse/` planned from `main`**, `-input=false`, saved and not applied, the
  slice that holds both decision 8 (a)'s switch and Stage 21 4.5's:

  | UTC | Variables | Plan |
  |---|---|---|
  | 21:43:48 | none, both switches at their default `false` | `No changes` |
  | 21:44:14 | `all_projects_tag_enabled=true` | `0 to add, 1 to change, 0 to destroy`: `aws_redshiftserverless_namespace.this`, its tags |
  | 21:44:37 | `data_transfer_role_enabled=true` | `2 to add`: `aws_iam_role.data_transfer[0]`, `aws_iam_role_policy.data_transfer[0]` |
  | 21:44:59 | both `true` | `2 to add, 1 to change, 0 to destroy` |

  A plan naming one switch takes the other at its default, so each plan in the sitting names both.
- **[Claude] `SageMakerStudioProjectUserRolePolicy`** read at 21:47:57: default version v77, updated
  2026-11-13 at 20:47:08, attached to both Sandbox project roles (`test-experimentation`'s is
  `datazone_usr_role_4gqfau9xuo6e4w_bi356s1sacz0cw`). It carries `ExistingRedshiftCompute`, `RssCreds`, `ComputeCredentials`,
  `RedshiftDataActions`, `AllowGetSecretForRedShift` and `DataConnectionAllProjectResources`, the
  statements 5.3, 5.4 and decision 8 rest on, and the simulator's verdicts on them read as on 2026-10-18.
- **[Claude] What the rows rest on**, read from the code and the register: the namespace's first database
  is `warehouse` (`first_database`), `lab` holds `QUOTA 1 TB`, so 5.2a's owed half is the `ALTER SCHEMA`
  alone; `sandbox` holds no schema but `lab`, so 5.2 creates its second schema for the step; `WH-7` fails
  while the wide tag is on one object alone, so it is red between the namespace's apply and the compute's
  re-apply; the `redshift` endpoint group carries `redshift-serverless` alone.
- **[Claude] The block written**: "The Sandbox warehouse sitting: 6h's items in order" in the stage file,
  before the deliverables, with every row steps 5 and 6 owe: the editor's first session, 5.2, 5.2a's owed
  half, 5.3, 5.4, 5.1, the tag on, 5.2b, the tag off unless it stands, 0.4's portal half and 6.4.
  §N.6 item 9 names 5.1, 5.2b and the editor alone.

## 2026-11-20 — 5.2b's network door read in the code

*Claude, in the session that applied 6d decision 6 and Stage 17 decision 7 the same day, on the user's request to prepare every pending sitting before raising anything and to minimise the plan's running time (*"otimize o plano e faça todas as preparações necessárias para que o tempo necessário para executar o plano seja minimizado"*). No AWS call: `terraform-live/sandbox/warehouse/` read.*

- **[Claude] The door**: `aws_vpc_security_group_ingress_rule.project_5439` (`security-group.tf`) is
  created per entry of `var.projects`, whose default holds `eighth-experimentation` alone, and is the slice's
  only ingress rule. The wide tag (`all_projects_tag_enabled`) writes `for-use-with-all-datazone-projects=true`
  on the namespace and the workgroup and lets `projects` take a second entry; it opens no port. So
  `test-experimentation`'s notebook, 5.2b's second project, opens no TCP connection to 5439 while that project
  is out of `projects`, and 5.2b as written would read the network's timeout (Lesson 42). The user's choice,
  in the waiting list's decision 8 row and `promotion.md` §N.12.4: `test-experimentation` in `projects`
  within the wide tag's applies of the sitting's steps 5 and 9, or 5.2b re-specified.

## 2026-11-22 — decision 8 (a)'s window taken as standing and 6.4 as keep; the standing change written and planned, not applied

*Claude, in a session the orchestrating session started for Stage 6h, in a worktree of its own, on the
laptop with the environment up for other stages and the Sandbox warehouse's compute down. The
infrastructure user, permission set `InfrastructureAccess`, through `awsds-infra-sandbox-1` (account
Sandbox Account 1). Reads and plans only, no apply and no AWS write. Times are UTC.*

- **[Claude] The reads before the question**, 2026-11-22 before 02:30: `describe-security-groups` named
  `test-experimentation`'s group `datazone-4gqfau9xuo6e4w-dev`, in the workgroup's VPC, beside
  `datazone-avhvbqn37ty7m8-dev`; `iam get-role` read `datazone_usr_role_4gqfau9xuo6e4w_bi356s1sacz0cw` under
  `awsds-sandbox-project-boundary`; `datazone list-projects` paired `4gqfau9xuo6e4w` with
  `test-experimentation`. In the code: `./aws/warehouse.py` reads the authored map from
  `sandbox/warehouse/variables.tf`, never from the state, so a map passed by `-var-file` reads `WH-7` fail;
  `.amazonaws.com` is on the proxy's Sandbox plane (`production/networking/hub-anchors.tf`), so a space
  reaches the Data API with no endpoint and without the `5439` rule.
- **[Claude] The options presented**: per sitting with `test-experimentation` in `projects` for the
  window (recommended), per sitting with 5.2b rewritten for the Data API, or standing. The per-sitting
  recommendation as the waiting list wrote it, the project out of the map and 5.2b from a notebook, was
  shown not to run: the notebook has no `5439` rule (the entry of 2026-11-20).
- **[user] Decision 8 (a)'s window**, in this session's chat, after asking for more context: *"Peço a
  solução C. Permanente. Um commit põe test-experimentation no mapa e deixa a tag ligada por padrão. Eu
  escrevo o código e rodo o plan, sem apply."*
- **[user] 6.4**, the same message: *"Pode manter o lab na 6.4."*
- **[Claude] The code**: `sandbox/warehouse/variables.tf`'s `projects` default gains
  `"4gqfau9xuo6e4w"` (quoted: the key begins with a digit), its role and group as read above, and
  `all_projects_tag_enabled` defaults to `true`. The comment beside the validation now says the access role
  gates the Data page, the `5439` rule the notebook, and the schema `GRANT` alone the Data API.
- **[Claude] The plans** of `sandbox/warehouse/` from the branch, Terraform 1.17.2, `-input=false`, saved
  to a scratch file and not applied:

  | UTC | Variables | Plan |
  |---|---|---|
  | 02:30:27 | `all_projects_tag_enabled=true`, `data_transfer_role_enabled=false` | *"Plan: 7 to add, 2 to change, 0 to destroy."* |
  | 02:31:29 | none, the new defaults | *"Plan: 7 to add, 2 to change, 0 to destroy."* |
  | 02:31:42 | `all_projects_tag_enabled=false` | *"Error: Invalid value for variable"* on `variable "projects"` |
  | 02:31:53 | both `true` | *"Plan: 9 to add, 2 to change, 0 to destroy."* |

  The seven adds are `test-experimentation`'s: `aws_iam_policy.project_warehouse`, `project_access_portal`,
  `aws_iam_role.project_access`, the three attachments and `aws_vpc_security_group_ingress_rule.project_5439`.
  The two changes are `aws_redshiftserverless_namespace.this`, its tags losing `AmazonDataZoneProject` and
  gaining `for-use-with-all-datazone-projects = "true"`, and `aws_iam_policy.project_warehouse["avhvbqn37ty7m8"]`,
  whose document's data source is read during apply *"(depends on a resource or a module with changes
  pending)"*: it references `aws_iam_role.project_access`, which gains an instance (`SUP-356`). The outputs
  `all_projects_tag` (create), `projects` and `project_access_role_arns` (update) change with them.
- **[Claude] The instrument** from the branch, `./aws/warehouse.py awsds-infra-sandbox-1`, 02:32:22 to
  02:32:42, exit 2, no call failed: `WH-7` fail, *"the map holds 2 projects and neither object wears
  for-use-with-all-datazone-projects"*; `WH-11` fail, `test-experimentation`'s role *"is missing
  awsds-sandbox-warehouse-project-4gqfau9xuo6e4w"*; `WH-9` a note, that project holding no connection. Both
  fails are the change's state before its apply, and they stand from the merge to the warehouse sitting's
  step 7 (`AWS_STATE.md` §C).
- **[Claude] The records**: the stage file's `Status`, decision 8 (the doors' gates restated, the window
  taken), 6.4, and the warehouse sitting's block (step 7 the standing apply, step 9 5.1's after half from
  `app-dbt-dev`, step 11 nothing); `waiting-on-the-user.md`, `promotion.md` §N.10 and §N.12, the runbook,
  `docs/SMUS.md`, `docs/NETWORK.md`, `docs/AWS_STATE.md` and the slice's README.
- **[Claude] The pull request**: [#363](https://github.com/felipenoris/AWS-DataScience/pull/363), the branch
  synced with `origin/main` at `1980abb2` by merge before it opened; `terraform fmt -check` clean, `make
  check` *"check: OK"*, every pre-commit hook passed or skipped, `./scripts/check-aws-supplement.py` OK on
  the synced tree.

## 2026-11-22 — pull request #363 merged, and the records it left stale

*Claude, in a session the orchestrating session started to write the rows of the sessions that finished
on 2026-11-22, in a worktree of its own. No AWS call: `git` and `gh` reads of the repository. Times are
UTC.*

- **[user] The merge** of [pull request #363](https://github.com/felipenoris/AWS-DataScience/pull/363),
  2026-11-22 at 03:24:00, squashed as `5771d272` on `main`.
- **[Claude] Read on `main`**: `terraform-live/sandbox/warehouse/variables.tf` holds `"4gqfau9xuo6e4w"` in
  `projects` and `default = true` for `all_projects_tag_enabled`. The change is not applied: the warehouse
  sitting's step 7 applies it, and until then `WH-7` and `WH-11` fail, as `AWS_STATE.md` §C records.
- **[Claude] The records the merge left stale**, in
  [pull request #367](https://github.com/felipenoris/AWS-DataScience/pull/367): the stage file's `Status`
  and the sitting's "Before it" step 2; `promotion.md` §N.10.1, §N.12.1's calendar and §N.12.4; `waiting-on-the-user.md`'s row for the
  standing change, removed, since its user part was the merge.

## 2026-11-22 — step 7's plan read again after pull request #369

*Claude, in the orchestrating session of `promotion.md` §N.9's day 2, with nothing up: a read-only plan
with `-input=false`, Terraform 1.17.2, at 06:27 UTC, from a tree whose `sandbox/warehouse/` files are
`main`'s at `82edff32`. Nothing was saved or applied.*

- **[Claude] `sandbox/warehouse/`** (`awsds-infra-sandbox-1`) with its defaults, the tag true since pull
  request #363: *"Plan: 7 to add, 2 to change, 0 to destroy."*, as step 7 expects. Created:
  `test-experimentation`'s access role, its portal and warehouse policies, their three attachments and its
  `5439` ingress rule. Updated in place: `eighth-experimentation`'s warehouse policy and the namespace. With
  `data_transfer_role_enabled=true`, 9, 2 and 0 (Stage 21's log).

## 2026-11-22 — Sandbox's `InfrastructureAccess` kept as a contributor of the Sandbox projects

*Claude, in a session the orchestrating session started to put the waiting list's decisions to the user one
at a time, with nothing up: `aws` reads as the infrastructure user (`InfrastructureAccess`,
`awsds-infra-sandbox-1`) and reads of the repository. Times are UTC.*

- **[Claude] The memberships, read at about 13:39** by `datazone list-project-memberships`: one
  `PROJECT_CONTRIBUTOR` group member in `test-experimentation` and in `eighth-experimentation`, two in each of
  `app-etl-dev`, `app-dbt-dev`, `app-ml-dev` and `app-genai-dev`, the second by inference `INT-25`'s bundle
  role. `get-group-profile` returns no `groupName` for these members, so which role each names was not read.
- **[Claude] What the card said**: the membership lets `WH-9` and the other instruments read the projects'
  connections and assets, and the procedures write through it: `runbooks/redshift-connection.md` §P step 4a's
  `UpdateConnection` (`EXC-17`), 6f 2.7's `delete-environment`, and the `create-environment` of 6f decision
  due 6 and Stage 17 1.5. Data Governance's `InfrastructureAccess` is a Lake Formation administrator
  (`data-governance/data/lakeformation.tf`), so the membership widens no reach of the infrastructure user over
  governed data. The domain's RAM share carries its permission at version 13 since 2026-11-19 (Stage 19 4.12),
  not the version 10 `waiting-on-the-user.md` names, so a custom designation is assignable from Sandbox;
  whether its categories cover those writes is unmeasured.
- **[user] The decision**, on a card at 13:40: *"Manter, aceito por escrito (Recomendado)"*, against
  "Trocar por designation customizada", "Remover a membership" and "Adiar este e os demais". The membership
  stays, with its revision trigger: a second operator who is not the lake's administrator, or a custom
  designation measured to cover the procedures' writes. `AWS_STATE.md`'s `EXC-17` names the acceptance and
  `institutional-delta.md` the read-only designation an institution would assign. 6f's half and the waiting
  list's row are written by the session that holds those files.

## 2026-11-22 — The Sandbox warehouse sitting's day 1: steps 1 to 4 and 6 to 9, the standing apply among them

*Claude, on the user's words in this session's chat: *"sobre o query editor, peço realizar a leitura pela
sessão no google chrome"* at 18:33:02 UTC and *"Sim, rode pelo Chrome"* at 18:36:26; *"Autorizo tudo"* at
18:48:12, naming 5.2, 5.2a, 5.3, 5.1's before half and the two spaces; at 19:16:35 *"Apply warehouse e
compute"*, *"GRANT/REVOKE do 5.2b"*, *"DROP USER do passo 9"* and *"Eu rodo o 5.4"*. The editor, the spaces'
terminals and the portal driven in the Data Scientist User's Chrome session; the SQL as `dbadmin` through the
Data API with the admin secret; the applies and the reads as the infrastructure user with
`InfrastructureAccess` in `Sandbox Account 1` (`awsds-infra-sandbox-1`) and `Data Governance Account`
(`awsds-infra-data`). From 18:29 to 19:38; times UTC. The step numbers are the sitting's, in the stage file's
"The Sandbox warehouse sitting".*

- **[Claude] Step 1, the Query editor's first session** (decision 3): `eighth-experimentation`'s *Query
  Editor* opened at 18:34:35, the new-editor prompt answered *Later*. Before a choice the toolbar read *Select
  connection* and *Database*, the list offering `Athena (SQL)` and `redshift-serverless.redshift`; the second
  was chosen at 18:35:17 and the database selector then read `sandbox`, *Isolated* on. The connection log at
  18:35:33: 13 rows since 18:35:00, all `IAMR:datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c` on `sandbox`
  with `IAM AssumeUser`, the first *initiating session* at 18:35:21.656 (session 1073946722), the application
  *Amazon Redshift Query Editor V2 - <access role's unique id>:28f1b390-…@5hkjdsy3umpi1c*, then two sessions
  of the editor's pool on the connection `axsiuoykrswosw`. The first editor session on `warehouse` was step
  2's switch, at 18:51:29. The step's command names `username`, which the view lacks: its columns are
  `user_name` and `auth_method` (refused at 18:29:44 and 18:29:56, then `svv_columns` read), corrected in
  place. **Decision 3's effect read: the editor opens on `sandbox`.**
- **[Claude] Step 2, 5.2** (verification vii): as the admin at 18:48:34 to 18:48:49, `CREATE SCHEMA neg52
  QUOTA 2 GB` and `CREATE TABLE neg52.t AS SELECT 1 AS x`, both `FINISHED`; the step's `QUOTA 1 GB` is under
  Redshift's 2048 MB floor (5b's log of the same day), corrected in place. In the editor as the project's
  user, read back from `sys_query_history`:

  | Statement | Query, start | Outcome |
  |---|---|---|
  | `CREATE TABLE lab.neg52_ctl AS SELECT 1 AS x;` in `sandbox` | 14512617, 18:49:06 | `success`, 252 ms |
  | `SELECT * FROM neg52.t;` | 14512622, 18:49:11 | *"ERROR: permission denied for schema neg52"* |
  | `CREATE TABLE public.neg52 (x INT);` in `warehouse`, schema `public` | 14512666, 18:51:53 | *"ERROR: permission denied for schema public"* |
  | `DROP TABLE lab.neg52_ctl;` back in `sandbox` | 14512676, 18:52:23 | `success`, 162 ms |

  The switch to `warehouse` ran the editor's own three statements at 18:51:29 (14512649 to 14512652,
  `success`). The database list at 18:51:20 offered `warehouse`, `dev`, `governed_trades`, `sandbox` and
  `awsdatacatalog`, and under `sandbox` the schemas `public` and `lab`; `neg52`, existing then, was not
  listed. `DROP SCHEMA neg52 CASCADE` at 18:52:38; `pg_namespace` then holds `lab` alone of the two.
  **vii answered: the admitted project reaches `lab` and nothing else**, and its create in `warehouse` is
  refused, so 1.2's `REVOKE` left no default grant.
- **[Claude] Step 3, 5.2a's owed half** (verification xiv): `ALTER SCHEMA lab QUOTA 1 TB;` in the editor at
  18:53:20 on `sandbox`: *"ERROR: Only superuser can alter schema quota."* The query id was not read. **xiv's
  owed half answered.**
- **[Claude] Step 4, 5.3 from `jup`'s terminal**, opened through *Code Spaces* → *Open in* → browser at 18:58;
  the identity at 18:59:05 `assumed-role/datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c/SageMaker`. Each
  refusal, `rc=254`:
  - `update-workgroup --max-capacity 8` at 18:59:05: *"…is not authorized to perform:
    redshift-serverless:UpdateWorkgroup on resource: arn:aws:redshift-serverless:us-west-2:<Sandbox
    account>:workgroup/d6989b98-5023-4b04-9ea7-d01d50c86448 because no identity-based policy allows the
    redshift-serverless:UpdateWorkgroup action"*;
  - `delete-usage-limit` with the all-zeros id at 19:00:32: the same form for `DeleteUsageLimit` on
    `usagelimit/00000000-0000-0000-0000-000000000000`, no `ResourceNotFoundException`;
  - `get-secret-value` on the admin secret at 19:01:20: *"…not authorized to perform:
    secretsmanager:GetSecretValue … because no identity-based policy allows the secretsmanager:GetSecretValue
    action"*.

  The plan expected the first two to name the SCP statement `DenyRedshiftCostGuardTamperingExceptInfrastructure`
  (read at 18:59:33: `Deny` of `DeleteUsageLimit`, `UpdateUsageLimit` and `UpdateWorkgroup` on `*` for every
  principal not matching `*AWSReservedSSO_InfrastructureAccess_*`). The trail at 19:01:48: `UpdateWorkgroup`
  at 18:59:07Z and `DeleteUsageLimit` at 19:00:33Z, `AccessDenied`, `requestParameters` `null`, `errorMessage`
  `HIDDEN_DUE_TO_SECURITY_REASONS` (`SUP-458`); `GetSecretValue` at 19:01:21Z, `AccessDenied`, the client's
  wording in full. `simulate-principal-policy` on the project role at 19:02:48 and 19:03:07:

  | Action | Resource | Decision | `AllowedByOrganizations` |
  |---|---|---|---|
  | `UpdateWorkgroup` | the workgroup's ARN | `explicitDeny` | `false` |
  | `UpdateWorkgroup` | `*` | `explicitDeny` | `false` |
  | `DeleteUsageLimit` | the all-zeros usage limit's ARN | `implicitDeny` | `null` |
  | `DeleteUsageLimit` | the workgroup's ARN | `implicitDeny` | `null` |
  | `DeleteUsageLimit` | `*` | `explicitDeny` | `false` |

  **5.3 answered**: the project role cannot raise the workgroup, delete its usage limit or read the admin
  secret. The SCP denies the first two, and the wording names the missing identity allow (`SUP-020`).
- **Step 5, 5.4 as the persona, not run**: the profile `awsds-scientist-sandbox` answered *"Error when
  retrieving token from sso: Token has expired and refresh failed"* at 19:01:48, and the user took the step
  (*"Eu rodo o 5.4"*). Owed, with verification viii.
- **[Claude] Step 6, 5.1's before half** (verification vi), `test-experimentation`'s portal from 19:03:55,
  before step 7:
  - *Compute* listed *SQL analytics (2)*, `project.athena` and `serverless.spark`, under the banner *"The
    Compute page is migrating to Resource blueprints."*
  - *Add compute* → existing Amazon Redshift Serverless offered one workgroup, `awsds-sandbox-warehouse`,
    where the plan expected none. With *IAM credentials* the form filled
    `jdbc:redshift://awsds-sandbox-warehouse.<Sandbox account>.us-west-2.redshift-serverless.amazonaws.com:5439/dev`
    and demanded *Name* and *Access role ARN*; *IAM Identity Center* was greyed, *"Trusted identity propagation
    is not enabled for this domain."* The access-role selector offered one role, the project's own
    `datazone_usr_role_4gqfau9xuo6e4w_bi356s1sacz0cw`.
  - With the name `neg51-before`, *Add compute* at 19:05:58 answered *"Unable to assume AccessRole. User:
    arn:aws:sts::<Sandbox account>:assumed-role/datazone_usr_role_4gqfau9xuo6e4w_bi356s1sacz0cw/28f1b390-…@bi356s1sacz0cw
    is not authorized to perform: sts:AssumeRole on resource: arn:aws:iam::<Sandbox
    account>:role/datazone_usr_role_4gqfau9xuo6e4w_bi356s1sacz0cw (Service: Sts, Status Code: 403, …)"*; the
    form was cancelled at 19:06:26.
  - The trail: the portal's reads from 19:04:01Z, `ListWorkgroups` at 19:04:31Z and `ListSecrets` at
    19:05:04Z, `ok`; the refused `AssumeRole` at 19:06:01Z by the project role's portal session on the role
    itself; Data Governance's `CreateConnection` at 19:06:01Z by `awsds-data-studio-domain-execution` in the
    session `user-28f1b390-…`, `ValidationException`, no message. From 19:05 the session holds `ListSecrets`
    and the refused `AssumeRole` alone, no `GetCredentials`. `WH-9` at 19:09:58 and 19:19:57: no Redshift connection in `test-experimentation`.
  - **vi's before half answered**: the portal lists the workgroup to a project outside the map, since
    `ListWorkgroups` has no resource scope, and the connection fails at its access role: the only role offered
    is the project role, which cannot assume itself. Nothing was created.
- **[Claude] Step 7, the standing apply** (decision 8 (a)), from a tree whose slices equal `origin/main`
  `7fb3724a`, the other sessions told at 19:17:
  - `sandbox/warehouse/` planned at 19:17:29 with `-var all_projects_tag_enabled=true -var
    data_transfer_role_enabled=false`: *"Plan: 7 to add, 2 to change, 0 to destroy."*, as the step expects:
    `test-experimentation`'s portal and warehouse policies, access role, three attachments and `5439` rule;
    `eighth-experimentation`'s warehouse policy and the namespace's tags
    (`AmazonDataZoneProject` → `for-use-with-all-datazone-projects`) in place.
  - Applied 19:18:08 to 19:18:21, exit 0: *"Apply complete! Resources: 7 added, 1 changed, 0 destroyed."*,
    `eighth-experimentation`'s policy counted unchanged (`SUP-356`); the role
    `awsds-sandbox-warehouse-access-4gqfau9xuo6e4w`, the rule `sgr-0a6a5eee6dd9bb596`. Re-planned *"No
    changes."*
  - `sandbox/warehouse-compute/` planned at 19:18:44: *"Plan: 0 to add, 1 to change, 0 to destroy."*, the
    workgroup's tags alone; applied 19:19:08 to 19:19:17, exit 0, *"Modifications complete after 2s
    [id=awsds-sandbox-warehouse]"*; re-planned *"No changes."*
  - `./aws/warehouse.py awsds-infra-sandbox-1`, without `--sql`: at 19:09 `exit=2`, `WH-7` and `WH-11` fail;
    at 19:19 `exit=0`, `WH-7` passing (*"for-use-with-all-datazone-projects=true on both objects, admitting
    every project in the account (6h decision 8 (a))"*) and `WH-11` passing for both projects. Counted from
    its lines, the script printing no totals: 9 pass, 2 fail, 6 note before; 11, 0, 6 after.
- **[Claude] Step 8, 5.2b, two projects on `lab`**: `jup-test-experimentation` opened at 19:21; `~/n10_direct.py`
  connects with `redshift_connector` (`iam=True`, `is_serverless=True`, database `sandbox`) on the space's
  own credentials, §J's direct door, as
  `assumed-role/datazone_usr_role_4gqfau9xuo6e4w_bi356s1sacz0cw/SageMaker`.
  - The first attempt at 19:21:48 printed nothing by 19:22:39 and was interrupted at 19:22:52; the
    connection log holds its session 1073815652 *initiating* and *authenticated* at 19:21:49 with no
    *disconnecting* row. The layers read at 19:22:55 to 19:23:25: the endpoint resolved, `5439` open,
    `get-workgroup` `AVAILABLE` and `get-credentials --db-name sandbox` answered, with the space's proxy
    variables set. The retry
    at 19:24:01 answered in 2 s: `IAMR:user-28f1b390-0041-7068-8cc7-9ccef94277d1@4gqfau9xuo6e4w`, `sandbox`.
    `SVV_USER_INFO`: user 107, created by that session, not a superuser.
  - `GRANT ROLE sbx_lab_rw` to that user at 19:25:55 (`f8787de7-35a6-4d24-b009-1002629d7542`, `FINISHED`).
    `lab.b52_eighth` from the editor (14915279, 19:26:27, `success`) and `lab.b52_test` from the terminal
    (14915284, 19:26:31, `success`); `pg_tables`: `b52_eighth` owned by
    `IAMR:datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c`, `b52_test` by user 107.
    `svv_relation_privileges`: `sbx_lab_rw` `SELECT` on `b52_eighth` alone.
  - The crossed verbs:

    | Who → table | Query, start | Outcome |
    |---|---|---|
    | eighth `SELECT lab.b52_test` | 14915302, 19:27:20 | `permission denied for relation b52_test` |
    | eighth `INSERT INTO lab.b52_test VALUES (2)` | 14915313, 19:28:00 | `permission denied for relation b52_test` |
    | test `SELECT lab.b52_eighth` | 14915316, 19:28:19 | `success`, one row |
    | test `INSERT INTO lab.b52_eighth VALUES (2)` | 14915319, 19:28:20 | `42501`, `permission denied for relation b52_eighth` |
    | test `DROP TABLE lab.b52_eighth` | 14915324, 19:28:47 | `42501`, the same wording |
    | eighth `DROP TABLE lab.b52_test` | 14915327, 19:28:55 | `permission denied for relation b52_test` |

    The editor ran one statement behind once: at 19:27:14 it re-ran the previous `CREATE` (14915300,
    *relation "b52_eighth" already exists*) under the cell holding the `SELECT`.
  - Each owner dropped its table at 19:29:35, the query ids not read; `pg_tables` `b52%` empty at 19:32:15.
    `REVOKE ROLE sbx_lab_rw` from user 107 at 19:32:34 (`9758e3fe-e174-4d98-8497-2e7b2fde6f4c`, `FINISHED`);
    the role's grantees then the per-project user alone. User 107 stays, holding nothing.
  - **1.5's callout answered**: a creator's tables are read by `sbx_lab_rw` only where a default privilege
    covers that creator. The `SELECT` on `b52_eighth` is attributed to the pair `--sql`'s `WH-14` counted at
    18:25 (*"1 default-privilege pair(s) cover future tables"*), no default-privilege view read; `b52_test`
    got none. A second project writing in `lab` owes runbook §T's pair for its creator before the other
    reads its tables, and owners alone `INSERT` or `DROP`.
- **[Claude] Step 9, 5.1's after half** (verification vi), `jup-app-dbt-dev`'s terminal from 19:36:02 as
  `assumed-role/datazone_usr_role_dnl3l158mbhrio_55hp9teamegf4g/SageMaker`:
  - `redshift-data execute-statement` on `sandbox`, `select count(*) from lab.hello`: the statement
    `944e1e80-e4f5-4ce3-929e-c204e7d5c24b`, `FAILED`, *"ERROR: permission denied for schema lab"*, created
    19:36:04.930 and updated 19:36:05.692. As the admin: query 14915417 at 19:36:05, user 108
    `IAMR:user-28f1b390-0041-7068-8cc7-9ccef94277d1@dnl3l158mbhrio`, created by that call
    (`last_ddl_timestamp` 19:36:05.326), holding no role; its session 1073938558 *initiating* at 19:36:05.322
    with `IAM AssumeUser`, the application *Amazon Redshift Data API - 944e1e80-… - DataAPISingle*.
  - The socket to the workgroup's `5439` at 19:36:25: the name resolved, then *"TimeoutError: timed out"*,
    `exit=1` at 19:36:45.
  - `DROP USER "IAMR:user-28f1b390-0041-7068-8cc7-9ccef94277d1@dnl3l158mbhrio"` at 19:38:11
    (`254fe035-b082-406e-abf1-c91482826663`, `FINISHED`); `SVV_USER_INFO` then lists users 100 to 103, 106 and
    107.
  - **vi's after half answered**: under the standing tag a project outside the map passes IAM, the Data API
    through `ExistingRedshiftCompute`, and stops at the schema `GRANT`; its notebook stops at the security
    group. The Data API lands on the per-person user, as the direct door does (`SUP-205`).
- **Step 10, 0.4's portal half, not run**: it needs `eighth-experimentation`'s contributor signed in from a
  browser profile of its own, and only the Data Scientist User's Chrome was connected. Owed, with
  verification xi.
- **[Claude] What the sitting left in Sandbox for this stage**: the standing tag and `test-experimentation`'s
  seven objects, applied; user 107 in the database, holding nothing. The default space
  `default-28f1b390-0041-7068-8cc7-9ccef94277d1` in `eighth-experimentation`'s second domain
  `d-p6gthxc82ckg`, created at 18:55:54 by a click on the portal's *JupyterLab* link under *IDEs*
  (`ml.t3.medium`, `sagemaker-distribution-cpu` 4.7), was `InService` at 19:34:29; *Code Spaces* created none
  in `test-experimentation`'s (`SUP-231`).

## 2026-11-22 — Steps 5 and 10 of the warehouse sitting: 5.4 as the persona and 0.4's portal half

*Claude, on the user's words in this session's chat: *"Sim, me passe as instruções."*, answering whether 5.4 and
0.4 run before the lowering. The user ran 5.4 from the laptop as the Data Scientist User with
`DataScientistAccess` in `Sandbox Account 1` (`awsds-scientist-sandbox`) and pasted its output; ran 0.4 in the
portal as the Governance Manager User, `eighth-experimentation`'s contributor, in a Chrome profile of its own
(*"Criei a conexão como Governance Manager. Agora apago a conexão?"*); and deleted the connection as the Data
Scientist User, the project's owner (*"Removi. Pode verificar, pfv."*). The reads as the infrastructure user
with `InfrastructureAccess` in `Sandbox Account 1` (`awsds-infra-sandbox-1`) and `Data Governance Account`
(`awsds-infra-data`). From 21:34 to 21:59.*

- **[Claude] Before**: the workgroup `AVAILABLE` at base 4 RPU at 21:34:47. `eighth-experimentation`'s members,
  read at 21:36: the Data Scientist User as owner (`28f1b390-…`), the Governance Manager User as contributor
  (`e8a1f320-…`), the project role and a group. `WH-9` at 21:35:38: `eighth-experimentation` holds one Redshift
  connection, `redshift-serverless.redshift` (`sandbox`, `lineageSync` off), and `test-experimentation` none.
  N.9's session held the lowering, and 6d 7.5's monitored window on `eighth-experimentation`, until this
  entry's reads.
- **[user] Step 5, 5.4** (verification viii), after `aws sso login --sso-session awsds-scientist --no-browser`
  (the profile's token read *"Token has expired and refresh failed"* at 21:36):

  ```text
  aws: [ERROR]: An error occurred (AccessDeniedException) when calling the GetCredentials operation: User: arn:aws:sts::<Sandbox Account 1>:assumed-role/AWSReservedSSO_DataScientistAccess_37932702010107f8/<data scientist user> is not authorized to perform: redshift-serverless:GetCredentials on resource: arn:aws:redshift-serverless:us-west-2:<Sandbox Account 1>:workgroup/d6989b98-5023-4b04-9ea7-d01d50c86448 with an explicit deny in an identity-based policy
  ```

- **[Claude] 5.4 in the trail**: Sandbox's `GetCredentials` at 21:47:58Z, `aws-cli/2.37.12`, `AccessDenied`,
  `errorMessage` `HIDDEN_DUE_TO_SECURITY_REASONS`, and `requestParameters`, `responseElements` and `resources`
  `null`: `SUP-458`'s behaviour, on an explicit deny. **viii answered yes**: the wording names an explicit deny
  in an identity-based policy, and no statement. `DenyMintingARedshiftDatabaseSession`
  (`terraform-live/identity/sso/policies-shared.tf`) is the identity tree's only statement naming the action,
  and the simulator matched it on 2026-10-18.
- **[user] Step 10, 0.4's portal half** (verification xi): *Compute → Data warehouse → Add compute → Connect to
  existing compute resources → Amazon Redshift Serverless*, `awsds-sandbox-warehouse`, *IAM credentials*, the
  project's access role. The portal created the connection.
- **[Claude] 0.4 read**:
  - Data Governance's trail: `CreateConnection` at 21:53:22Z, no error code, caller
    `assumed-role/awsds-data-studio-domain-execution/user-e8a1f320-e0b1-70fc-22c1-40cdce5152ef`, the response's
    connection `466a5qzjj5nfrk`. Sandbox's trail holds none.
  - Sandbox's trail: the access role's `GetCredentials` on `sandbox` at 21:51:35, 21:51:42 and 21:53:25, session
    `e8a1f320-e0b1-70fc-22c1-40cdce5152ef@5hkjdsy3umpi1c`, `aws-sdk-java/2.59.3`, no error code: the form's
    calls, in the contributor's session name.
  - `get-connection` at 21:54: `awsds-sandbox-warehouse.redshift`, `REDSHIFT`, scope `PROJECT`,
    `environmentUserRole` the project role `datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c`, access role
    `awsds-sandbox-warehouse-access-avhvbqn37ty7m8`, JDBC to `sandbox` on `5439`, status `READY`, `lineageSync`
    enabled, job `cqsmsbqin5yr2o` on `cron(53 21 * * ? *)`, the creation's minute, daily (`SUP-207`).
    `list-job-runs` at 21:55:04: none.
  - **xi answered: nothing stops a contributor.** The portal created a project connection for a
    `PROJECT_CONTRIBUTOR` as it did for the owner at 3.2, with the project's role and access role, the pair
    the owner's connection carries. It adds a lineage job on the warehouse's meter, which the form enables.
- **[user] The delete**, as the owner, in the portal.
- **[Claude] After**: Data Governance's trail, `DeleteConnection` at 21:57:17Z on `466a5qzjj5nfrk`, caller
  `assumed-role/awsds-data-studio-domain-execution/user-28f1b390-0041-7068-8cc7-9ccef94277d1`, no error code;
  Sandbox's, the access role's `GetCredentials` twice at 21:57:01 in session
  `28f1b390-0041-7068-8cc7-9ccef94277d1@5hkjdsy3umpi1c`. At 21:57:38 `get-connection` answered
  *"ResourceNotFoundException … Cannot find connection with id: 466a5qzjj5nfrk"* and `list-job-runs` on
  `cqsmsbqin5yr2o` *"The given Job doesn't exist."*: the job left with its connection, without a run.
  `list-connections --type REDSHIFT` holds `axsiuoykrswosw` `redshift-serverless.redshift` alone, `sandbox`,
  `lineageSync` `False`, `READY`. `./aws/warehouse.py awsds-infra-sandbox-1` at 21:58:02: 11 pass, 6 note,
  0 fail, `WH-9` as before.
- **[Claude] Left by these steps**: nothing. N.9's session told at 22:02 that it may lower.

## 2026-11-23 — The Status, decision 8 and xi read against day 1, nothing up

*Claude's hand, a side session of the session coordinating 2026-11-22's batch, on the branch
`claude/prep-pending-sittings-369d94`, at the user's request in that session's chat to review the pending
plan again; a subagent of this session read the stage text against the logs, and Claude read each
finding's two sides before writing it. No AWS call.*

- **[Claude] The Status**: its older clauses owed pass 3's negatives and the standing apply; they now say
  the warehouse sitting's day 1 ran them, the apply at 19:18 UTC (the entries of 2026-11-22). Decision 8's
  text records the apply.
- **[Claude] xi** answered *"yes, a contributor can"* to a question asking whether anything stops one; it
  now reads *"no, nothing stops a contributor"*, the entry of 2026-11-22's wording.
- **[Claude] 6.4 in `promotion.md` §N.6 item 9**: its plan put 6.4 on §N.10's day 2, and the day's record,
  pull request #384's, did not name it; after that pull request's merge (`663aee70`) the record says
  `lab` kept (6.4, taken 2026-11-22), as §N.10.4 step 3 does.

## 2026-12-11 — `redshift.md` §U's steps 1 and 5 for `test-experimentation`, prepared for SB2 with nothing up

*Claude's hand, the session orchestrating SB2's preparation on the user's words "Faça toda a preparação
necessária para a sessão prevista para hoje, SB2. Antecipe para agora tudo o que for possível, e faça toda a
preparação de artefatos, no que for possível preparar neste momento sem o ambiente no ar.", the
infrastructure user signed in. Reads only, as the infrastructure user with `InfrastructureAccess` through
`awsds-infra-sandbox-1`. Times UTC.*

- **[Claude] The project**, at 20:10:36: `test-experimentation` (`4gqfau9xuo6e4w`) `ACTIVE`; `list-connections`
  lists eleven connections, none of type `REDSHIFT`, so §U's step 4 deletes nothing. The project reads no
  governed share, so §U's step 2 revokes nothing.
- **[Claude] The namespace**, at 20:10:43: `awsds-sandbox-warehouse` `AVAILABLE`, no workgroup. Its admin
  secret last rotated on 2026-11-19 at 00:23:23 with no workgroup (`EXC-13`), and the next rotation falls by
  2026-12-19 at 01:59:59, after SB2's date.
- **[Claude] The register** holds one user for the project, user 107 of 2026-11-22, created by 5.2b's direct
  session and holding nothing since 19:32:34 that day; no per-project user and no environment role.
- **[Claude] Written in the stage file**: "SB2: `redshift.md` §U's steps 1 and 5 for `test-experimentation`",
  the reads of every user, role, ownership and privilege of the project, then the `DROP USER` of the user
  the first read lists, on the user's word, and `./aws/warehouse.py --sql`. Unrun.
