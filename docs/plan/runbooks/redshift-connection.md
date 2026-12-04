# Runbook — the Redshift connection (moved)

This runbook is [`redshift.md`](redshift.md) since 2026-12-04, the estate's Redshift runbook. This page stays
so that the stage logs which link here still resolve, and nothing is maintained in it.

A section cited here by its letter has the same letter there:

| Section of this runbook | In [`redshift.md`](redshift.md) |
|---|---|
| §O, the layers of a project's write | [§O](redshift.md#o-the-pieces); the identities and the database users are [§I](redshift.md#i-identities-doors-and-database-users) |
| §S, adding a schema | [§S](redshift.md#s-adding-a-schema) |
| §P, wiring a project, its steps 4 and 4a | [§P](redshift.md#p-wiring-a-project) |
| §U, unwiring a project | [§U](redshift.md#u-unwiring-a-project) |
| §T, projects sharing a schema | [§T](redshift.md#t-projects-sharing-a-schema); the `RedshiftDbRoles` finding is in [§I](redshift.md#i-identities-doors-and-database-users) |
| §F, which layer a failure came from | [§F](redshift.md#f-a-failure-by-its-wording), by the failure's wording |
| §J, SQL from a notebook | [§J](redshift.md#j-sql-from-a-notebook); the cost of a session is also [§C](redshift.md#c-cost-and-its-guards) |
| §G, reading a governed share from a project | [§G](redshift.md#g-reading-a-governed-share-from-a-project); the producer's side is [§W](redshift.md#w-the-governed-warehouse-in-production), a product subscribed to a workgroup of the project's own [§K](redshift.md#k-the-warehouse-in-the-sagemaker-catalog), and the warehouse's tables through a federated catalog [§E](redshift.md#e-other-engines) |
| §V, the instruments and the JupyterLab door's script | [§V](redshift.md#v-the-instruments) |

The page as it stood is in the repository's history:
`git show 066df2d6:docs/plan/runbooks/redshift-connection.md`.
