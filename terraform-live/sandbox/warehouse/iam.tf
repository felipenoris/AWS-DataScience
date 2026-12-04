# ------------------------------------------------------- the namespace role (5b 1.5, decision 5)
#
# This is the principal COPY and UNLOAD run as, which makes it exactly the role D13 is about: a
# warehouse that could read a lake prefix directly would be a second producer into the governed
# lake, outside Lake Formation. The auto-mounted `awsdatacatalog` database does not run as it:
# Redshift calls Glue and Lake Formation as the session's IAM principal, in both measurements the
# access role below (SUP-139, SUP-461).
#
# It reaches nothing, by 5b decision 5: no s3:* on any of the five lake buckets, no
# lakeformation:GetDataAccess, no glue: anything. COPY from awsds-sandbox-lake is the plausible first
# ask and it has no demander yet; a role with no policy makes the first grant a deliberate act with a
# named requester.
#
# It exists at all because a namespace wants one: `default_iam_role_arn` is what Redshift assumes
# for those operations, and leaving it unset would have the service pick or refuse rather than have
# this repository name an empty role on purpose. WH-1 reads that it holds no policy; an attached
# policy is a diff somebody has to explain.
resource "aws_iam_role" "namespace_exec" {
  name        = "${local.name}-exec"
  description = "Redshift Serverless namespace role (Stage 5b step 1.5). Deliberately holds NO policy: D13 keeps the warehouse off every lake prefix until a named requester asks (decision 5)."

  assume_role_policy = data.aws_iam_policy_document.namespace_trust.json
}

data "aws_iam_policy_document" "namespace_trust" {
  # Both service principals, and neither is redundant. `redshift.amazonaws.com` is what the
  # documented Redshift role trust uses and what the provisioned service assumes;
  # `redshift-serverless.amazonaws.com` is this design's own control plane. Naming only one is the
  # kind of guess whose failure arrives as a COPY that cannot assume its own role.
  statement {
    sid     = "RedshiftAssumesThisRole"
    effect  = "Allow"
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["redshift.amazonaws.com", "redshift-serverless.amazonaws.com"]
    }

    # The confused-deputy pair. Without them any account's Redshift namespace could name this role.
    condition {
      test     = "StringEquals"
      variable = "aws:SourceAccount"
      values   = [data.aws_caller_identity.current.account_id]
    }

    condition {
      test     = "ArnLike"
      variable = "aws:SourceArn"
      values   = ["arn:aws:redshift-serverless:${var.region}:${data.aws_caller_identity.current.account_id}:namespace/*"]
    }
  }
}

# ------------------------------------------------------------ layer 2: the project role's reach
#
# One policy per admitted project, resource-scoped to this account's workgroups. What it grants is
# AWS's own same-shape list from the SMUS Redshift access-role sample, minus everything that sample
# asks for and this design refuses:
#
#   sqlworkbench:* on *      refused as an unmeasured wildcard, not by any gate in this repository:
#                            check-iam-wildcards.py matches `arn:aws:iam::*:` and scans the identity
#                            plane, so it neither sees this slice nor judges an action (read
#                            2026-09-21). The project role already carries
#                            SageMakerStudioProjectUserRolePolicy, whose sqlworkbench grants are the
#                            portal's own; the sqlworkbench actions the portal calls as the access
#                            role are that role's portal policy below (6h 3.5, trail of 2026-10-10).
#   redshift:*               refused - those are the provisioned cluster APIs. This design has no
#                            cluster, and 5b 3.1 denies creating one organization-wide. The portal
#                            called none of them (6h 3.5, trail of 2026-10-10).
#   secretsmanager:*         refused on the admin secret above all: a project role that can read the
#                            namespace admin's credential has the admin's rights, and layer 3 stops
#                            meaning anything. A purpose-made secret for the project's own database
#                            user is a different object and is 6h decision 2's fallback.
#   redshift-data:*          absent from this document. A plain JDBC/psycopg connection over 5439
#                            does not touch the Data API at all. AWS's
#                            SageMakerStudioProjectUserRolePolicy grants the family to the project
#                            role on a workgroup tagged with its project (simulated 2026-10-18, 6h 5.3),
#                            so the omission here closes nothing for that role. The access role, which
#                            carries no AWS policy, holds only the Data API calls a data source
#                            makes, in its portal policy below (SUP-460).
resource "aws_iam_policy" "project_warehouse" {
  for_each = var.projects

  name        = "${local.name}-project-${each.key}"
  description = "Layer 2 of the Redshift connection (Stage 6h step 2.2): mint a database session on this account's warehouse. Attached to the SMUS project role for project ${each.key}."
  policy      = data.aws_iam_policy_document.project_warehouse[each.key].json
}

data "aws_iam_policy_document" "project_warehouse" {
  for_each = var.projects

  # The credential call and the two reads that ride with it. GetCredentials is what mints a database
  # session; GetWorkgroup and ListTagsForResource are how the portal resolves the compute and reads
  # layer 1's tag off it. All three are scoped to the workgroup ARN pattern of this account and
  # region - never `*`, which would admit a workgroup in any account this role might ever reach.
  #
  # The wildcard is on the id, and it has to be (measured at 5b step 1.9, 2026-09-20). A workgroup's
  # ARN carries a service-minted UUID, not its name, and a destroy/re-create under the same name
  # produces a different one: `workgroup/75b926c8-…` became `workgroup/4b0577a2-…` across one
  # `make down`/`make up`. So a policy naming this workgroup's ARN exactly would authorize nothing
  # after the next session, and the failure would arrive as a project whose queries stopped
  # authenticating with no diff anywhere. The name is stable and the id is not; the ARN carries the
  # id; therefore the resource is the account-and-region pattern. The same reading constrains the
  # 5b 3.2 SCP, which must not name a usage limit by ARN either - that id moved too.
  statement {
    sid    = "MintADatabaseSessionOnThisAccountsWarehouse"
    effect = "Allow"
    actions = [
      "redshift-serverless:GetCredentials",
      "redshift-serverless:GetWorkgroup",
      "redshift-serverless:ListTagsForResource",
    ]
    resources = [
      "arn:aws:redshift-serverless:${var.region}:${data.aws_caller_identity.current.account_id}:workgroup/*",
    ]
  }

  # ListWorkgroups takes no resource - it is how a client discovers which workgroup it may use
  # instead of being told one. Without it the portal's dropdown is empty and the only path left is a
  # hand-typed JDBC URL.
  statement {
    sid       = "ListingWorkgroupsHasNoResource"
    effect    = "Allow"
    actions   = ["redshift-serverless:ListWorkgroups", "redshift-serverless:ListNamespaces"]
    resources = ["*"]
  }

  # The project role must be able to assume the access role below, and this is stated here rather
  # than relied on. AWS's cross-account procedure publishes the access role's trust policy and never
  # mentions granting the project role anything - which implies one of the managed policies the
  # service attaches already carries it. That is a claim about an AWS managed policy's contents, and
  # AWS edits those (Lesson 49): a grant that works today because somebody else's document happens
  # to include it is a grant with no owner. One resource, this project's access role only.
  statement {
    sid       = "AssumeThisProjectsAccessRole"
    effect    = "Allow"
    actions   = ["sts:AssumeRole"]
    resources = [aws_iam_role.project_access[each.key].arn]
  }
}

resource "aws_iam_role_policy_attachment" "project_warehouse" {
  for_each = var.projects

  role       = data.aws_iam_role.project[each.key].name
  policy_arn = aws_iam_policy.project_warehouse[each.key].arn

  lifecycle {
    # The boundary is the check, and it is checked here rather than trusted. A role that is not
    # under awsds-sandbox-project-boundary is not a project role this estate governs, whatever its
    # name looks like, and giving it GetCredentials would put a database session outside D13 - the
    # exact property the Bedrock grant chose its own shape to keep (Stage 6e decision 8).
    precondition {
      condition     = try(data.aws_iam_role.project[each.key].permissions_boundary, null) != null && can(regex("policy/${local.boundary_name}$", data.aws_iam_role.project[each.key].permissions_boundary))
      error_message = "${each.value.role_name} does not carry the D13 permissions boundary ${local.boundary_name}. A role outside the boundary is not a SMUS project role this estate governs, and layer 2 is not attached to one."
    }
  }
}

# ------------------------------------- the access role, one per admitted project (6h 3.1, 3.2)
#
# The portal requires this role, and AWS's documentation says it does not (measured 2026-09-21, by
# the user, in the portal, on a same-account connection). AWS's "Gaining access to Amazon Redshift
# resources" splits into two procedures: the same-account one is three steps and names no access
# role at all - the admin tags the objects and "must send you a username and password" - while the
# access role, its trust policy and the `RedshiftDbUser` tag all live under "resources in a
# different account". The form's own help repeats it: "Access role ARN is optional. Required when
# connecting to resources in a different AWS account."
#
# The form then refuses to submit without it, in this account, for this workgroup. "AWS Secret" is
# marked optional beside it and the access role is not. So the implemented form and the documented
# procedure disagree, and the form is what has to be satisfied.
#
# The role is the better outcome anyway. The API's own credential model (`create-connection`'s
# `redshiftProperties.credentials`) is a tagged union with exactly two variants, `secretArn` and
# `usernamePassword` - there is no IAM variant. The portal's "IAM credentials" is this role plus the
# `RedshiftDbUser` tag, which is how it reaches a database with no standing credential anywhere.
# That is what 6h decision 2 asked for and could not find a mechanism for; the mechanism is here,
# and the purpose-made secret that decision 2 held in reserve is not needed.
resource "aws_iam_role" "project_access" {
  for_each = var.projects

  name        = "${local.name}-access-${each.key}"
  description = "Stage 6h 3.1: the access role the SMUS project's Redshift connection assumes to mint a database session. Required by the portal form even same-account, where AWS's own procedure names no such role."

  assume_role_policy = data.aws_iam_policy_document.project_access_trust[each.key].json

  # `RedshiftDbUser` decides the database user, which is why the value is the project role's name
  # rather than something new. AWS: the tag "determines the federated database user within the
  # databases". No page read on 2026-09-21 said whether the platform uses it verbatim or prefixed;
  # `sys_query_history` joined to `pg_user` settled it on 2026-10-10 (6h step 1.4): Redshift
  # prefixes it, so the database user is `IAMR:datazone_usr_role_<project>_<env>`, which is also
  # what a direct IAM session from JupyterLab would resolve to.
  #
  # `RedshiftDbRoles` is deliberately absent. It would map a database role at first sign-in and save
  # the GRANT, but AWS: "In a case where you pass a role name that doesn't exist in the database,
  # it's ignored" - a typo would produce a session with no privileges and nothing anywhere saying
  # why. Layer 3 stays in SQL, where WH-12 reads it back.
  tags = { RedshiftDbUser = each.value.role_name }
}

data "aws_iam_policy_document" "project_access_trust" {
  for_each = var.projects

  # AWS's documented trust policy for this role, kept whole. All three statements name the project
  # role, so only that project can assume it - the tag on the workgroup admits the project to the
  # compute and this admits it to the role, and both are keyed off the same map entry.
  statement {
    sid     = "TheProjectRoleAssumesThisRole"
    effect  = "Allow"
    actions = ["sts:AssumeRole"]

    principals {
      type        = "AWS"
      identifiers = [data.aws_iam_role.project[each.key].arn]
    }

    # The external id is the project id. Same-account it is not a confused-deputy guard - both roles
    # are here - but it is what AWS's sample sends and what the portal fills, so a connection built
    # by the portal would fail an assume without it.
    condition {
      test     = "StringEquals"
      variable = "sts:ExternalId"
      values   = [each.key]
    }
  }

  # The session carries who is querying, not just which project. `datazone:userId` is a principal tag
  # the portal sets on the project role's session, and propagating it as the source identity is what
  # makes 6h 3.5's CloudTrail reading able to name a person rather than a role - the question 6d
  # step 7 left open when `StartSession` turned out to be called as the project role.
  statement {
    sid     = "TheSessionCarriesTheUsersIdentity"
    effect  = "Allow"
    actions = ["sts:SetSourceIdentity"]

    principals {
      type        = "AWS"
      identifiers = [data.aws_iam_role.project[each.key].arn]
    }

    condition {
      test     = "StringLike"
      variable = "sts:SourceIdentity"
      values   = ["$${aws:PrincipalTag/datazone:userId}"]
    }
  }

  # Session tags, and the pair is required rather than decorative: the portal tags the assumed
  # session with the project and the domain, and this is the statement that permits it. Both values
  # are pinned, so a session tagged with another project's id cannot be minted through this role.
  statement {
    sid     = "TheSessionIsTaggedWithThisProjectAndDomain"
    effect  = "Allow"
    actions = ["sts:TagSession"]

    principals {
      type        = "AWS"
      identifiers = [data.aws_iam_role.project[each.key].arn]
    }

    condition {
      test     = "StringEquals"
      variable = "aws:RequestTag/AmazonDataZoneProject"
      values   = [each.key]
    }

    condition {
      test     = "StringEquals"
      variable = "aws:RequestTag/AmazonDataZoneDomain"
      values   = [var.datazone_domain_id]
    }
  }
}

# The access role carries the same layer 2 policy as the project role. One authored document, two
# holders: the project role for a direct IAM session from JupyterLab, the access role for the
# portal's connection. Giving the access role its own copy is how the two would drift (Lesson 33).
resource "aws_iam_role_policy_attachment" "project_access_warehouse" {
  for_each = var.projects

  role       = aws_iam_role.project_access[each.key].name
  policy_arn = aws_iam_policy.project_warehouse[each.key].arn
}

# What the portal's own flow calls, and every action here is in CloudTrail rather than in a sample.
# This policy is the access role's alone: the project role reaches the dropdown with the shared
# document above and never makes these calls. Read from the account's trail on 2026-10-10, after the
# connection was created and read `Available`:
#
# The event name is not the action. CloudTrail logged events `GetResources` and `ExecuteQuery`; the
# denial message on those same events names the action being authorized, and it is neither:
#
#   event GetResources  -> sqlworkbench:CreateConnection   AccessDenied x12  access role
#   event GetResources  -> sqlworkbench:DriverExecute      AccessDenied x7   access role (lifted)
#   event GetCatalogs   -> glue:GetCatalogs                AccessDenied x7   access role
#   event GetNamespace  -> redshift-serverless:GetNamespace AccessDenied x1  access role (lifted)
#   event GetDatabase   -> Lake Formation, not IAM: "Insufficient Lake Formation permission(s):
#                          Required Describe on raw"       x8                project role
#   redshift-serverless:GetWorkgroup   ok x3   access role
#   redshift-serverless:GetCredentials ok x4   access role
#   redshift-serverless:ListWorkgroups ok x1   project role
#
# The `raw` refusal is not a gap. The query editor enumerates every Glue database it can see and
# meets the lake's raw layer, where this project holds no `DESCRIBE`. Granting it would be a
# governance change (GOVERNANCE.md's grant rules), not a connection fix, so it stays refused.
#
# The policy grants the two real sqlworkbench actions plus the rest of the unconditional set of
# AmazonRedshiftQueryEditorV2NoSharing v9 - the "operate the editor" surface. That managed policy
# carries both real actions (`DriverExecute` unconditionally, `CreateConnection` under
# `aws:RequestTag/sqlworkbench-resource-owner = $${aws:userid}`); it is not attached because it also
# brings `redshift:DescribeClusters` for a cluster this design does not have and a secret-creation
# grant, and because AWS edits a managed policy under its holders (Lesson 49).
#
# The owner-scoped half is deliberately not granted: saved queries, notebooks and charts carry a
# `sqlworkbench-resource-owner` tag, and `sqlworkbench:*` would let one project's session read and
# delete another principal's, account-wide, with a second project's access role (6h decision 8)
# widening it again. `CreateConnection` is unconditional: the portal's request carries no owner tag
# (6h 3.5's trail), so the managed policy's condition would refuse it.
resource "aws_iam_policy" "project_access_portal" {
  for_each = var.projects

  name        = "${local.name}-access-portal-${each.key}"
  description = "Stage 6h 3.5: the calls the SMUS portal's connection makes as the access role, measured from CloudTrail - the query-editor surface, the namespace read, and the tag reads that resolve RedshiftDbUser."
  policy      = data.aws_iam_policy_document.project_access_portal[each.key].json
}

data "aws_iam_policy_document" "project_access_portal" {
  # checkov:skip=CKV_AWS_356:the sqlworkbench and tag actions below are NOT resource-scopable - AWS's own AmazonRedshiftQueryEditorV2NoSharing puts them in a statement it names `NonResourceLevelPermissions` with Resource `*`, tag:GetResources is an account-wide API, and lakeformation:GetDataAccess takes no resource type, Lake Formation's grants being its scope. The constraint is the role's trust policy: only this project's role can assume it, with the project id as the external id
  # checkov:skip=CKV_AWS_111:the writes here are query-editor session state (tabs, workspace settings) and query execution, none of which takes a resource ARN. The owner-scopable half - saved queries, notebooks, charts - is deliberately NOT granted, which is what would have carried a resource constraint
  for_each = var.projects

  # The namespace read the portal makes alongside GetWorkgroup. The id is a wildcard for the same
  # reason the workgroup's is: the ARN carries a service-minted UUID, not the name.
  statement {
    sid       = "ReadThisAccountsNamespace"
    effect    = "Allow"
    actions   = ["redshift-serverless:GetNamespace"]
    resources = ["arn:aws:redshift-serverless:${var.region}:${data.aws_caller_identity.current.account_id}:namespace/*"]
  }

  # The query-editor surface. `sqlworkbench` publishes no resource ARN for these, so the resource is
  # `*` and the containment is the role's trust policy: only this project's role can assume it.
  statement {
    sid    = "OperateTheQueryEditorSession"
    effect = "Allow"
    actions = [
      # These are the refused actions, not the CloudTrail event names. The events read
      # `GetResources` and `ExecuteQuery`; the actions those events authorize, named in the denial
      # message, are `CreateConnection` and `DriverExecute`. A policy written from the event name
      # grants nothing, and the refusal that follows is identical to the first one.
      "sqlworkbench:CreateConnection",
      "sqlworkbench:DriverExecute",
      # the rest of the unconditional set of AmazonRedshiftQueryEditorV2NoSharing v9, which is what
      # a session needs to exist: no saved query, notebook or chart is reachable through any of them.
      "sqlworkbench:GenerateSession",
      "sqlworkbench:GetAccountInfo",
      "sqlworkbench:GetAccountSettings",
      "sqlworkbench:GetUserInfo",
      "sqlworkbench:GetUserWorkspaceSettings",
      "sqlworkbench:PutUserWorkspaceSettings",
      "sqlworkbench:GetAutocompletionMetadata",
      "sqlworkbench:GetAutocompletionResource",
      "sqlworkbench:GetSchemaInference",
      "sqlworkbench:GetQueryExecutionHistory",
      "sqlworkbench:ListQueryExecutionHistory",
      "sqlworkbench:ListConnections",
      "sqlworkbench:ListTabs",
      "sqlworkbench:PutTab",
      "sqlworkbench:DeleteTab",
    ]
    resources = ["*"]
  }

  # The catalog list the query editor fetches, refused to the access role with `An unknown error
  # occurred` - Glue's denial message carries neither the action nor the resource, so the action
  # comes from the event name here and the grant is the narrowest ARN pair that covers it.
  statement {
    sid     = "ListTheCatalogsTheQueryEditorOffers"
    effect  = "Allow"
    actions = ["glue:GetCatalogs"]
    resources = [
      "arn:aws:glue:${var.region}:${data.aws_caller_identity.current.account_id}:catalog",
      "arn:aws:glue:${var.region}:${data.aws_caller_identity.current.account_id}:catalog/*",
    ]
  }

  # A governed table Lake Formation shares to this account from the lake's (Stage 9 9.5's datashare,
  # registered there as the federated database governed_trades), read through the warehouse's consumer
  # database of the same name. The Redshift consumer calls Glue as this role, the session's IAM
  # principal, and never as the project role the database user is named after (refused 2026-10-25,
  # glue:GetTable); Lake Formation's grant to this role decides which tables, and this decides only
  # that the catalog may be read.
  statement {
    sid     = "ReadTheGovernedShareCatalog"
    effect  = "Allow"
    actions = ["glue:GetDatabase", "glue:GetDatabases", "glue:GetTable", "glue:GetTables"]
    resources = [
      "arn:aws:glue:${var.region}:${local.lake_catalog_id}:catalog",
      "arn:aws:glue:${var.region}:${local.lake_catalog_id}:database/governed_trades",
      "arn:aws:glue:${var.region}:${local.lake_catalog_id}:table/governed_trades/*",
    ]
  }

  # A product the project subscribes to and reads in place (Stage 19 pass 5, variables.tf
  # `subscribed_products`). Redshift calls Glue on the resource link in this account and on its
  # target in the producer's, as this role. DataZone names a link after its target (Lesson 85), so
  # the link's half names the subscription target database's tables by wildcard; the target's half
  # names the producer's one table. Lake Formation's grants decide which rows either half reaches.
  dynamic "statement" {
    for_each = length(lookup(var.subscribed_products, each.key, [])) > 0 ? [var.subscribed_products[each.key]] : []

    content {
      sid     = "ReadTheSubscribedProductsCatalog"
      effect  = "Allow"
      actions = ["glue:GetDatabase", "glue:GetDatabases", "glue:GetTable", "glue:GetTables"]
      resources = distinct(flatten([
        for p in statement.value : [
          "arn:aws:glue:${var.region}:${data.aws_caller_identity.current.account_id}:catalog",
          "arn:aws:glue:${var.region}:${data.aws_caller_identity.current.account_id}:database/${p.link_database}",
          "arn:aws:glue:${var.region}:${data.aws_caller_identity.current.account_id}:table/${p.link_database}/*",
          "arn:aws:glue:${var.region}:${local.producer_catalog_id}:catalog",
          "arn:aws:glue:${var.region}:${local.producer_catalog_id}:database/${p.producer_database}",
          "arn:aws:glue:${var.region}:${local.producer_catalog_id}:table/${p.producer_database}/${p.producer_table}",
        ]
      ]))
    }
  }

  # An Iceberg materialized view over a table of this account (Stage 19 verification xiv,
  # `iceberg_materialized_views`). Redshift reads the source's catalog entry as this role; the view's
  # own reads are `ReadTheSubscribedProductsCatalog`'s wildcard on the same database.
  dynamic "statement" {
    for_each = length(lookup(var.iceberg_materialized_views, each.key, [])) > 0 ? [var.iceberg_materialized_views[each.key]] : []

    content {
      sid     = "ReadTheMaterializedViewsSources"
      effect  = "Allow"
      actions = ["glue:GetDatabase", "glue:GetDatabases", "glue:GetTable", "glue:GetTables"]
      resources = distinct(flatten([
        for v in statement.value : [
          "arn:aws:glue:${var.region}:${data.aws_caller_identity.current.account_id}:catalog",
          "arn:aws:glue:${var.region}:${data.aws_caller_identity.current.account_id}:database/${v.source_database}",
          "arn:aws:glue:${var.region}:${data.aws_caller_identity.current.account_id}:table/${v.source_database}/${v.source_table}",
        ]
      ]))
    }
  }

  # The view is an Iceberg table Redshift registers in the Glue Data Catalog: `CREATE MATERIALIZED VIEW
  # ... USING ICEBERG` creates it, a refresh commits a new metadata location by `UpdateTable`, and
  # `DROP MATERIALIZED VIEW` deletes it, each as this role. One table name per view.
  dynamic "statement" {
    for_each = length(lookup(var.iceberg_materialized_views, each.key, [])) > 0 ? [var.iceberg_materialized_views[each.key]] : []

    content {
      sid     = "WriteTheMaterializedViewsTable"
      effect  = "Allow"
      actions = ["glue:CreateTable", "glue:UpdateTable", "glue:DeleteTable"]
      resources = distinct(flatten([
        for v in statement.value : [
          "arn:aws:glue:${var.region}:${data.aws_caller_identity.current.account_id}:catalog",
          "arn:aws:glue:${var.region}:${data.aws_caller_identity.current.account_id}:database/${v.view_database}",
          "arn:aws:glue:${var.region}:${data.aws_caller_identity.current.account_id}:table/${v.view_database}/${v.view_name}",
        ]
      ]))
    }
  }

  # The federated catalog Stage 21 step 4.1 registers this namespace as, read by Redshift in the
  # producer's session (Stage 21 step 8.3). Redshift calls Glue as this role (SUP-139), and pass 4's
  # trail read Redshift's catalog list with no statement here naming the catalog. The ARN forms are the
  # data transfer role's statement plus the table form of step 4.4. Pass 4's trail held no
  # `lakeformation:GetDataAccess` request, so none is granted. Lake Formation's grants of step 8.8
  # decide which tables the role reaches.
  dynamic "statement" {
    for_each = var.federated_catalog_read_enabled && each.key == var.federated_catalog_reader ? [var.federated_catalog_name] : []

    content {
      sid     = "ReadTheFederatedCatalog"
      effect  = "Allow"
      actions = ["glue:GetCatalog", "glue:GetDatabase", "glue:GetDatabases", "glue:GetTable", "glue:GetTables"]
      resources = [
        "arn:aws:glue:${var.region}:${data.aws_caller_identity.current.account_id}:catalog",
        "arn:aws:glue:${var.region}:${data.aws_caller_identity.current.account_id}:catalog/${statement.value}",
        "arn:aws:glue:${var.region}:${data.aws_caller_identity.current.account_id}:catalog/${statement.value}/*",
        "arn:aws:glue:${var.region}:${data.aws_caller_identity.current.account_id}:database/${statement.value}/*",
        "arn:aws:glue:${var.region}:${data.aws_caller_identity.current.account_id}:table/${statement.value}/*",
      ]
    }
  }

  # The product's data, and an Iceberg view's source and files, are in S3 under locations Lake
  # Formation holds, so Redshift asks Lake Formation for credentials as this role, which holds no S3
  # grant there. The governed share never needed it: its data is in a Redshift datashare.
  dynamic "statement" {
    for_each = length(lookup(var.subscribed_products, each.key, [])) + length(lookup(var.iceberg_materialized_views, each.key, [])) > 0 ? [each.key] : []

    content {
      sid       = "LakeFormationVendsTheSubscribedProductsData"
      effect    = "Allow"
      actions   = ["lakeformation:GetDataAccess"]
      resources = ["*"]
    }
  }

  # A Redshift data source on the project's connection (Stage 19 step 6, Stage 21 2.2). DataZone
  # validates it at creation as this role, in a session the project role opens, and calls
  # `redshift-data:ListDatabases` first; each run of the source calls `redshift-data:ExecuteStatement`
  # for its catalog queries, in a session of the same name (SUP-460). The metadata reads and
  # `ExecuteStatement` take the workgroup as their resource (the Service Authorization Reference), so
  # the scope is the layer-2 pattern above. The statement runs as this role's database user, the
  # per-project user, and reaches what its `GRANT`s reach, through the Data API from wherever the
  # role's credentials work.
  statement {
    sid    = "ImportTheWarehousesMetadataForADataSource"
    effect = "Allow"
    actions = [
      "redshift-data:ListDatabases",
      "redshift-data:ListSchemas",
      "redshift-data:ListTables",
      "redshift-data:DescribeTable",
      "redshift-data:ExecuteStatement",
    ]
    resources = [
      "arn:aws:redshift-serverless:${var.region}:${data.aws_caller_identity.current.account_id}:workgroup/*",
    ]
  }

  # A run polls the statements it started with `DescribeStatement` and reads them with
  # `GetStatementResult` (SUP-460); `CancelStatement` and `ListStatements` complete AWS's set. These
  # actions take no resource, so the scope is the session: AWS's `RSDataIAMSession`
  # (SageMakerStudioProjectUserRolePolicy v77) limits the same four to the statements the calling
  # session owns.
  statement {
    sid    = "ReadTheDataSourcesOwnStatements"
    effect = "Allow"
    actions = [
      "redshift-data:DescribeStatement",
      "redshift-data:GetStatementResult",
      "redshift-data:CancelStatement",
      "redshift-data:ListStatements",
    ]
    resources = ["*"]

    condition {
      test     = "StringEquals"
      variable = "redshift-data:statement-owner-iam-userid"
      values   = ["$${aws:userid}"]
    }
  }

  # The tag reads AWS names for "signing in using IAM credentials", where the database user comes
  # from a tag key and value. Unexercised as of 2026-10-10 - the trail shows no `tag:GetResources`,
  # and the sqlworkbench refusals may have stopped the flow before it got here. The condition is
  # AmazonRedshiftQueryEditorV2NoSharing's: the read is only permitted when the query editor is the
  # caller, so this cannot become a general tag-enumeration grant on the account.
  statement {
    sid       = "ResolveOwnPrincipalTagsThroughTheQueryEditor"
    effect    = "Allow"
    actions   = ["tag:GetResources", "tag:GetTagKeys"]
    resources = ["*"]

    condition {
      test     = "StringEquals"
      variable = "aws:CalledViaLast"
      values   = ["sqlworkbench.amazonaws.com"]
    }
  }
}

resource "aws_iam_role_policy_attachment" "project_access_portal" {
  for_each = var.projects

  role       = aws_iam_role.project_access[each.key].name
  policy_arn = aws_iam_policy.project_access_portal[each.key].arn
}

# --------------------------------------- the data transfer role (Stage 21 step 4.5, decision 3 (b))
#
# The role data lake access names when the federated catalog of Stage 21 step 4.1 is opened to the
# Iceberg engines: AWS Glue and Amazon Redshift assume it to move data to and from S3. Its trust and
# its four actions are AWS's prerequisites page's ("Prerequisites for managing Amazon Redshift
# namespaces in the AWS Glue Data Catalog", read 2026-11-18), which grants no S3 action. The page
# puts every action on `*`; the resources here are this account's catalog, the federated catalog
# and the namespace's key. It exists only while `data_transfer_role_enabled` is true, for the
# sitting, and the update-catalog call that names it is a command of that sitting.
resource "aws_iam_role" "data_transfer" {
  count = var.data_transfer_role_enabled ? 1 : 0

  name        = "${local.name}-data-transfer"
  description = "Stage 21 step 4.5: the data transfer role data lake access names on the federated catalog ${var.federated_catalog_name}. Created for the sitting and removed after it."

  assume_role_policy = data.aws_iam_policy_document.data_transfer_trust[0].json
}

data "aws_iam_policy_document" "data_transfer_trust" {
  count = var.data_transfer_role_enabled ? 1 : 0

  # AWS's trust policy as the page writes it, with no condition. Which source keys Glue and Redshift
  # send on this assumption is unread, and a condition the service does not satisfy fails as an
  # assume nobody can attribute; step 4.5 reads the caller in CloudTrail.
  statement {
    sid     = "GlueAndRedshiftAssumeThisRole"
    effect  = "Allow"
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["glue.amazonaws.com", "redshift.amazonaws.com"]
    }
  }
}

resource "aws_iam_role_policy" "data_transfer" {
  count = var.data_transfer_role_enabled ? 1 : 0

  name   = "data-transfer"
  role   = aws_iam_role.data_transfer[0].id
  policy = data.aws_iam_policy_document.data_transfer[0].json
}

data "aws_iam_policy_document" "data_transfer" {
  count = var.data_transfer_role_enabled ? 1 : 0

  # The account's catalog, the federated catalog, its child catalogs (one per Redshift database) and
  # their databases (one per schema), in the ARN forms of AWS's "Specifying AWS Glue resource ARNs".
  # A Data Catalog operation needs its resource and every ancestor, so the account's catalog is listed.
  statement {
    sid     = "ReadTheFederatedCatalog"
    effect  = "Allow"
    actions = ["glue:GetCatalog", "glue:GetDatabase"]
    resources = [
      "arn:aws:glue:${var.region}:${data.aws_caller_identity.current.account_id}:catalog",
      "arn:aws:glue:${var.region}:${data.aws_caller_identity.current.account_id}:catalog/${var.federated_catalog_name}",
      "arn:aws:glue:${var.region}:${data.aws_caller_identity.current.account_id}:catalog/${var.federated_catalog_name}/*",
      "arn:aws:glue:${var.region}:${data.aws_caller_identity.current.account_id}:database/${var.federated_catalog_name}/*",
    ]
  }

  # The namespace's key, the account data CMK. Its key policy delegates to IAM only for calls through
  # Redshift Serverless (sandbox/data/'s AllowRedshiftServerlessViaServiceInThisAccount), so this
  # statement reaches the key on that path alone. A call through S3, the path AWS's page writes into
  # a customer managed key's policy for this role, is sandbox/data/'s GenerateDataKeyDecryptDataTransferRole,
  # which names the role directly while that slice's data_transfer_key_statement_enabled is true.
  statement {
    sid       = "UseTheNamespaceKey"
    effect    = "Allow"
    actions   = ["kms:GenerateDataKey", "kms:Decrypt"]
    resources = [local.data_key_arn]
  }
}
