# `production/warehouse/` — the data half of the governed Redshift warehouse

The compute half is [`../warehouse-compute/`](../warehouse-compute/), layer `[E]`. Why the slice is a
pair, what each half holds and what `make down ENV=production` removes are Stage 5b's; what this
account's copy changes is [`stage-09`](../../../docs/plan/stages/stage-09-deployment-targets.md)
step 9.1; the decision behind the warehouse is
[`D40`](../../../docs/plan/decisions/D40-redshift-warehouse.md); the instrument is
`./aws/warehouse.py`. Applied since 2026-10-23 (Stage 9 step 9.1).

## One row per object this slice owns

| Object | What it is, and the rule |
|---|---|
| `aws_redshiftserverless_namespace.this` | the namespace `awsds-prod-warehouse`, under `alias/awsds-prod-data`, with a Redshift-managed admin secret and the three audit log exports on from birth. Its name is a **contract**: the three log-group paths below are derived from it by the service. No `AmazonDataZoneProject` tag: no SMUS project is admitted (step 9.3) |
| `aws_cloudwatch_log_group.audit["userlog"\|"connectionlog"\|"useractivitylog"]` | `/aws/redshift/awsds-prod-warehouse/<type>`, retention **30 days**, encrypted under the account data CMK (Stage 9 decision 8). Created **before** the namespace (`depends_on`): a group the service creates itself arrives `Never Expire` (`EXC-10`). The key policy's CloudWatch statement must name `/aws/redshift/*` before the first apply |
| `aws_iam_role.namespace_exec` | `awsds-prod-warehouse-exec`, trusted by `redshift.amazonaws.com` and `redshift-serverless.amazonaws.com` with the confused-deputy pair. **It holds no policy** (step 9.2): `COPY` and `UNLOAD` run as it, the principal D13 is about. `awsdatacatalog` reads as the session's IAM principal (`SUP-461`) |
| `aws_security_group.warehouse` | the workgroup's group, in VPC-Workloads. Ingress `5439/tcp` from the job security group and from each deployment project's; **no egress rule at all**. Its description names the job group alone: EC2 keeps the one a group is created with |
| `aws_vpc_security_group_ingress_rule.jobs_5439` | the jobs' rule, from `awsds-prod-jobs` (`production/sagemaker/`, Stage 9 decision 12 (a)), group to group, never a CIDR |
| `aws_vpc_security_group_egress_rule.jobs_to_warehouse_5439` | the same path's other half, on `awsds-prod-jobs`, whose egress otherwise reaches the interface endpoints and the S3 gateway alone (Stage 9 step 9.4, applied 2026-10-25) |
| `aws_vpc_security_group_ingress_rule.projects_5439` | one rule per deployment project, from the project's security group, group to group (Stage 19 decision 16 (b), step 4.11, applied 2026-11-12): the warehouse workflow's Glue job connects from it |
| `aws_cloudwatch_metric_alarm.compute_capacity` | `ComputeCapacity > 4` on the workgroup. The ratchet is irreversible, so the alarm says *a manual `UpdateWorkgroup` is owed*. Notifies `awsds-prod-alerts` (`production/foundation/`, Stage 8 decision 5) |
| `aws_cloudwatch_metric_alarm.data_storage` | `DataStorage` above the dollar threshold, on the **namespace** dimension, so it keeps working while the compute is destroyed. The only bound on **total** storage. Notifies the same topic |
| `aws_redshift_data_share_authorization.trades_lf_to_lake` (`datashare.tf`) | the datashare `trades_lf`, SQL in `governed` (Stage 9 9.5 step 1, in no state), authorized to the lake's Data Catalog, `DataCatalog/<the lake's account>`, the id from `production/data/`'s state. Writes off, and `allow_writes` undeclared: the provider reads it back as unset, and a declared `false` plans a replacement. Adopted from the hand-made authorization of 2026-10-25 by an `import` block, removed after the apply; the provider keeps the resource only while the identifier reads `AUTHORIZED`, and this slice's apply re-created it on 2026-10-26 after verification xxiv's revoke and re-grant. The consumer's half is `data-governance/data/warehouse-share.tf` |

## What Sandbox's slice has and this one does not

The `projects` map, the per-project layer-2 policies and the access roles: no project of the domain
is admitted by tag, so the governed class has no project tag, no connection and no access role, and
`./aws/warehouse.py` `WH-7` reads the absence of the tag as the pass. Production is associated with
the domain since 2026-11-11 and holds a deployment project (Stage 19 decision 6 (b)), whose role
reaches the warehouse by named grants (decision 16 (b), step 4.11): `GetCredentials` and
`GetWorkgroup` in `production/studio/warehouse.tf` and this slice's `projects_5439` rule, applied
2026-11-12, and the database role `gov_trades_rw`, granted 2026-11-16. The alerts topic is
`production/foundation/`'s, where Stage 8 decision 5 created it, not an `observability/` slice's.

## The `REVOKE` this slice cannot express

Redshift creates every new database's `public` schema with `USAGE` and `CREATE` granted to the group
`PUBLIC`, so every database user in the namespace can create objects there until that is revoked.
There is no Terraform resource for a `REVOKE`; it is SQL, run once per database from the admin
credential, through the Data API (step 9.3). For this slice's own first database and the one the
service adds beside it:

```sql
-- database `warehouse`, the namespace's inert first database (Stage 5b step 1.6)
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
REVOKE ALL ON DATABASE warehouse FROM PUBLIC;
```

The same statements are owed for `dev` and for the class container `governed`, which step 9.3
creates; 9.3 reads each database's ACL first, since Sandbox's readings disagree on a fresh database.

## The admin secret's rotation while the compute is down

AWS says a rotation attempted with no workgroup attached fails and is not retried. Sandbox's first
scheduled rotation ran on 2026-10-20 with no workgroup and succeeded (`EXC-13`); this secret rotates on
the same 30-day schedule. Its first rotation, on 2026-11-22 at 01:17 UTC with no workgroup, succeeded, and
the database took the new password, read through the Data API with the compute up the same day (`EXC-13`,
`promotion.md` §N.8.3, Stage 19's log).
