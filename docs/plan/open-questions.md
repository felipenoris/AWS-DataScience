# Open questions

Only things to find out by doing. A question that turns into a choice becomes a decision file, not a
longer entry here. A question keeps its number, which other files cite as `OQ nn` or "open question
nn", and an answered one says where it was answered.

---

## Questions

1. **Which domain name to register (D15 phase 2).** The user's input. It blocks Stage 13 alone: nothing
   before the public web tier registers or publishes anything, and internal endpoints are `*.internal`
   names certified by the internal CA. Registration and validation take time, so it is decided before
   Stage 13 starts.
2. **D7/D28's verifications: the pipeline applying the MWAA Serverless workflow, and a failed run debugged
   with no Airflow UI.** Answered: the first by pipeline #71 (2026-10-24, INT-14), a path retired
   2026-11-17 when the CI/CD CLI took over creating the workflows (Stage 19 item 31); the second by
   [Stage 10](stages/stage-10-orchestration-promotion.md) decision 11 (2026-10-22), which gives
   `DeploymentManagerAccess` the `airflow-serverless:` reads, so the person who approves a promotion reads
   why its run failed. MWAA Serverless has offered an Airflow UI since 2026-11-12 (`CreateAirflowUiUrl`,
   [`upstream-releases.md`](upstream-releases.md)). Application entry points are kept plain containers, so
   SageMaker Pipelines and self-managed Airflow, documented and not built, remain viable.
3. **AZ name-to-ID mapping across accounts.** Measured 2026-08-12 in Stage 1b step 6: every account with
   a profile returned the same mapping, `us-west-2a` → `usw2-az2`, `b` → `az1`, `c` → `az3`, `d` → `az4`,
   the names not in ID order ([the log](../log/log-stage-01b-identity-and-controls.md); `./aws/AZs.py`
   regenerates it into `aws/output/AZs.txt`). Subnets anchor on `zone_id` anyway: a vended account's
   mapping need not match, and a mismatch would show only as cross-AZ transfer on the peerings' bill.
   `./aws/AZs.py` is re-run after every vend.
4. **Layer assignments.** The `[P]`/`[D]`/`[E]` letters are cost judgements based on estimates. Read
   against the real bill on 2026-10-20 ([Stage 12](stages/stage-12-observability-finops.md) step 5.2,
   PR #211), no letter moves, and the choice is Stage 12's decision due 3, the user's.
5. **CodeArtifact's ecosystem coverage.** Answered by the documentation: Cargo is covered, the `crates`
   repository on `public:crates-io` beside `pypi` (`terraform-live/production/registry/codeartifact.tf`),
   and the domain is kept idle until a consumer exists (Stage 7 decision 6). No `cargo` fetch through it
   has run, as no `pip install` has (INT-02); its first consumer measures it. Julia and R have no
   external connection: the house image bakes Julia, R and Rust in, and the compute plane's list on the
   proxy carries PyPI's, crates', Julia's and CRAN's names ([`architecture.md`](architecture.md), the
   egress designs).
6. **Whether SageMaker Studio can block file download.** Narrowed 2026-08-16 and accepted as `TM-07`
   ([threat model](threat-model.md)): no product control exists, and AWS's official mitigation, a
   lifecycle configuration disabling the JupyterLab download extensions
   (`aws-samples/sample-disable-sagemaker-jupyterlab-download`), is a UI control a user with a terminal
   reverts.
7. **The cross-account integrations.** Each is an `INT-nn` row of [`integrations.md`](integrations.md),
   with its verdict.
8. **How much of the S3 console survives the `aws:SourceVpce` condition** (INT-06). Answered 2026-10-23
   ([Stage 9](stages/stage-09-deployment-targets.md) 8.2, from a laptop with no tunnel): under the
   persona's principal branch (D39), `DataScientistProdAccess` gets one page, the object listing under a
   named prefix reached by its URL, with its downloads; the bucket list (`s3:ListAllMyBuckets`, which the
   set lacks), the bucket's root and every bucket-level tab refuse, and `README.md` says so.
9. **Whether sampled or synthetic Staging data makes the integration tests meaningful.** Closed
   2026-10-22 by Stage 9 decision 3 (D20 amended): Staging reads the governed lake in place, read-only, so
   its tests meet production's distribution and volume; the residual is `TM-25`.
10. **How far the Sandbox ordinal propagates.** The token is an ordinal integer (`awsds-infra-sandbox-1`,
    `-2`, …; `docs/plan/conventions.md`), and the SSO profile carries it. Of the other per-unit tokens
    D35 names, the `Environment` tag value is `sandbox` for every unit (the user, 2026-08-13; Stage 1c
    step 7.8): an ordinal there would mean an organization-policy edit at every vend, and per-unit cost is
    read by account. Open, decided with N=2 in hand:
    - the `<env>` token, the `terraform-live/sandbox/` tree and `ENV=sandbox`;
    - the `Owner=sso-group-data-scientists` value, where D35's `<bu>` may read better than an ordinal: a
      group says who is in it, while a profile names an account, and holding both shapes is consistent,
      the group on the people axis and the profile on the account axis (Lesson 9);
    - the bucket name `awsds-sandbox-lake` (Stage 16): bucket names are global, so a second unit cannot
      reuse it, and the answer is an input of a second unit's slices.
11. **What `AWSOrganizationsFullAccess` reaches from inside a vended account.** Answered. Measured
    2026-08-15 ([Stage 2's log](../log/log-stage-02-terraform-foundation.md)): nearly inert in a plain
    vended account, while in `Identity` it reaches the organization's policy writes, because Stage 2 step
    5.1's delegation names the account. Decided the same day: Control Tower's assignment stays, and
    [Stage 2](stages/stage-02-terraform-foundation.md) step 5.1a narrows the delegation's write statements
    to `InfrastructureAccess` by an `aws:PrincipalArn` condition, which Stage 2 verification ix answered on
    2026-08-16: the document accepts it, the Control Tower admin's duplicate `AttachPolicy` is refused and
    `InfrastructureAccess`'s still reaches the delegation (`SUP-030`, `DEL-10`). One human administering
    Management, Log Archive and Audit at once is [`institutional-delta.md`](institutional-delta.md)'s.

## SageMaker Unified Studio findings

Things the product does that the plan assumed differently, found by reading AWS's documentation against
the objectives.

12. **The notebooks' default Spark runtime runs outside the VPC.** SMUS notebooks run Spark on Amazon
    Athena for Apache Spark by default, outside the endpoint policies, the flow logs and every
    `aws:SourceVpce` condition of the data perimeter ([`architecture.md`](architecture.md)); EMR
    Serverless, EMR and Glue are the VPC-capable runtimes, chosen per notebook through Spark Connect.
    Answered at Stage 6: `DenyAthenaSparkStartSession`, an SCP on `athena:StartSession`, `UpdateSession`
    and `StartCalculationExecution` (decision 3, applied 2026-08-21), removes Spark and keeps Athena SQL,
    D13's query path, which the Tooling blueprint's Athena flag would remove with it; decision 1 took
    `EmrServerless` as the notebooks' Spark runtime (2026-08-21). Athena's SCP refusal names no policy, so
    its probe is a contrast pair (`SUP-118`). Athena Spark's PrivateLink release (2026-04-21) moved only the
    client's path to a session (`SUP-117`), and the deny's revision trigger is executors in this estate's
    subnets under its security group ([Stage 6a](stages/stage-06a-unified-studio.md) decision 3). Since
    2026-04-23 the native notebook's Python kernel runs in the domain-level VPC while its default Spark
    runtime is still Athena's (read 2026-10-18, [`docs/SMUS.md`](../SMUS.md)); `L-DBBAE884` read 2 on
    2026-09-12, so such a notebook may start in Sandbox, unmeasured.
13. **Notebooks do not carry the signed-in person to the data.** In an Identity Center domain a
    notebook's data access resolves through the project role, so the DLP requirement *"restrict who can
    read which database, table, column and row"* has the project, not the person, as its unit of grant.
    The lever is trusted identity propagation (TIP), the Tooling parameter
    `enableTrustedIdentityPropagationPermissions` per project profile; its documented cost is that remote
    access stops working, and JupyterLab and Visual ETL resolve through the project role either way. Both
    stages answered: Stage 5a decision 6 (the user's, 2026-08-18) meets the objective at the role and
    project grain (`docs/GOVERNANCE.md`, "The grain"), per-person attribution an exploration, and Stage 6
    decision 2 (2026-08-21) locked TIP `"false"`, non-editable, in both project profiles, so remote access
    won. Stage 5a verification viii maps the per-person options and their costs, none required:
    - TIP reaches the query path alone. A notebook's Spark Connect path is full-table on every engine,
      with neither TIP nor fine-grained access; the fine-grained route is a `project.spark.fineGrained`
      connection, on Glue interactive sessions in `test-experimentation` (read 2026-11-14,
      [`docs/SMUS.md`](../SMUS.md)'s `EmrServerless` row). Since 2026-08-19 the native notebooks carry the
      person to Athena, Redshift and EMR Serverless in a TIP profile, not to Glue, EMR on EC2 or
      JupyterLab, and a TIP profile still refuses remote space connections (read 2026-10-18).
    - TIP is also a per-connection setting (`enable_trusted_identity_propagation`,
      [`docs/SMUS.md`](../SMUS.md)), so one Redshift connection could carry the person with the profile at
      `"false"`; whether the profile's value caps the connection's is unread.
    - S3 Access Grants takes `DIRECTORY_USER` and `DIRECTORY_GROUP` grantees, per person on project
      storage, but Sandbox's instance has no Identity Center association (read 2026-08-24), and creating
      one is a decision of its own; Stage 16 decision 2 took the IAM grain and defers directory grantees
      here.
14. **The remote-IDE path is a file channel to a laptop.** `sagemaker:StartSession` with the AWS Toolkit
    attaches a laptop's VS Code to a running space, an [`objectives.md`](objectives.md) objective, so it
    is not denied, and it bypasses whatever a browser IDE restricts (question 6). Accepted as `TM-08`
    ([threat model](threat-model.md), measured 2026-09-12): the scoping is AWS's tag-scoped Allow on the
    project role (`AmazonDataZoneProject`, `AmazonDataZoneUser`), with `sagemaker:RemoteAccess` on
    `CreateSpace`/`UpdateSpace` as the kill-switch, and the method the estate uses is
    [6d](stages/stage-06d-unified-studio-remainder.md) decision due 4. The residual: remote sessions
    authenticate with IAM credentials even in Identity Center domains and persist up to 12 h after portal
    logout, 6d step 7.7's to measure. A second laptop channel, the Athena ODBC driver 2.2.0.1 or later
    (since 2026-09-11), is `TM-22`.
15. **"As many instances as they like" is a cost statement before it is an access statement.** Each
    JupyterLab or Code Editor space is an instance billed by the hour, and D11's "pay nothing while idle" is a
    property of the design, not of the user's habits. Answered at Stage 6a by idle shutdown (steps 1.5 and
    8.1, 2026-08-21) and an instance-type list (3.1), the list reaching jobs alone since
    `sagemaker-denies-v0.2.0` (2026-09-07, the user's decision for the remote-IDE floor). Since 2026-11-22 a
    member sets a space's idle timeout from 60 minutes to 365 days (the user's decision) in a project whose
    owner has run *Update project* since (`app-etl-dev` alone on 2026-11-23, `SUP-380`), so
    `make down ENV=sandbox`'s app sweep is what bounds a forgotten space. SMUS workflows are MWAA, so Stage
    10's orchestrator and this feature are one surface.

## Questions raised during execution

16. **`Log Archive` and `Audit` had no Region ceiling.** Closed 2026-08-14 by
    [Stage 1d](stages/stage-01d-org-wide-enablement.md) step 12 (decision 10), which enabled the Region
    control and both root-user controls on `Security`: every governed account sits under `us-west-2`, and
    `Sandboxes` is the only OU with none (D37). GuardDuty, Security Hub and Macie are not exempt in the
    control, so each runs in `us-west-2` or is denied.
17. **Whether `InfrastructureAccess` is bound to the VPN.** Decided 2026-08-17 as option (a), left off the
    VPN: the VPN host is a `[D]` instance stopped between sessions, and a deny admitting only its address
    would leave nothing but break-glass able to start it. Closed by
    [D39](decisions/D39-access-by-identity.md), which binds no permission set to a network; the trade is
    in [`institutional-delta.md`](institutional-delta.md) and the
    [Stage 4 log](../log/log-stage-04-vpn.md).
18. **Does `lakeformation:CreateLFTag` make the governance manager an "LF-Tag creator", and therefore able
    to grant data it cannot read?** AWS gives the `Grant with LF-Tag expressions` permission implicitly to
    *"the data lake administrator and the LF-Tag creator"*, and no page says whether a creator is any
    principal able to create tags or the creator of the tag in question; this lake's tags were created by
    the infrastructure user, through Terraform. The persona's `AdministerLakeFormation` carries
    `CreateLFTag`, so under the first reading it could grant `SELECT` on data its `DenyReadingTheRows`
    refuses it, a power never decided. Settled only by a governance-manager session attempting a
    tag-expression grant, never by more reading: [Stage 6a](stages/stage-06a-unified-studio.md)
    verification xii, unanswered. If yes, whether the delegation is wanted is a decision; if no, Stage 5a
    decision 5 (the persona tags and does not grant) stands.
19. **When do the catalog crawlers run?** `awsds-data-raw` and `awsds-data-dropbox` were created never-run
    (Stage 5a pass 1), and no principal can start them: `DenyCatalogMaintenanceRunsExceptMaintenanceRole`
    admits only `awsds-data-catalog-maintenance` or a service principal, that role is trusted by
    `glue.amazonaws.com` alone, and `Schedule` is `null` on both, so Glue's own scheduler is the one path
    the design permits, and it is off. A standing schedule was rejected on cost (`maintenance.tf`:
    DPU-hour with a 10-minute billed minimum, which a run on demand pays per event; `DL-3` checks the
    rejection) for "on demand, before a pickup", which has no demander. The question is who, or what
    event, demands a run; loosening the SCP or the trust is no answer, since it trades a control for a
    manual run. The crawlers differ:
    - **the drop-box's** cadence is a latency promise to the person who uploaded a file. Whether Glue's S3
      event-driven crawl presents as `aws:PrincipalIsAWSService` and lands on the SCP's allow side is
      [Stage 5a](stages/stage-05a-data-foundation.md) verification iv, unanswered; a refusal there blocks
      event-driven ingestion as the SCP is written.
    - **`raw`'s** may be moot: Stage 9's pickup wrote `curated.trades` from the drop-box with no `raw`
      zone and no crawler, the Iceberg writer registering its own table (read 2026-10-23).

    The drop-box accepts files (`PutObject` since 2026-08-20) and nothing catalogues them; a delivered file
    waits for the next pickup, and starting a crawler would not empty the box. A project role joining
    `writer_role_patterns` would become a drop-box writer, so this question is read before that grant.
20. **Does `datazone:Get*` in the governance manager's set reach `GetEnvironmentCredentials`, and carry
    the set past its own `DenyReadingTheRows`?** `OwnTheDataZoneDomain`
    (`terraform-live/identity/sso/policies-approvers.tf`) states its intent as the approval verbs and
    admits `datazone:Get*`, which matches `GetEnvironmentCredentials`, while the statement below it denies
    the sibling vending API, `lakeformation:GetDataAccess`, by name. With `datazone:CreateProjectMembership`
    in the same statement, the set could add itself to a project and ask its environment for credentials,
    and the vended session is a different principal the set's deny does not follow (Lesson 28 read
    backwards). It is INT-11's credential-vending axis: what a service hands a principal that the principal
    could not ask for directly. The domain association's RAM permission holds both `GetEnvironmentCredentials`
    and `GetDomainExecutionRoleCredentials`, so the answer is an IAM statement, not a sharing one. No page
    consulted says what the API requires of its caller or which role it returns (Lesson 30), so it is settled
    by attempting it, [6d](stages/stage-06d-unified-studio-remainder.md) step 6.1's verification xvii, the
    user's: (a) denied, closed; (b) it vends and the D13 boundary caps what the vended role reads, so the
    wildcard is narrowed anyway; (c) it vends a principal that reads rows, so `Get*` becomes an enumeration
    and every wildcard in the approver sets is audited.

    **The membership is a door of its own.** DataZone hands an owner's or a contributor's portal session
    the project role (Stage 18 6.1), whose query editor reads the project's tables with no compute
    (Stage 18 7.2), so a governance manager made a member reads them past `DenyReadingTheRows` with no
    `GetEnvironmentCredentials` call. A domain-defined designation narrows it (API-only since 2026-10-29,
    `SUP-384`): [Stage 19](stages/stage-19-smus-native-data-product.md)'s `subscription-approver`
    (decision 15 (d)) withholds the Project, Connections, and Notebooks and Querybooks categories that
    `PROJECT_CONTRIBUTOR` grants, and in `deploy-production`'s portal on 2026-11-22 every page needing the
    project's connections refused, with no `GetEnvironmentCredentials` and no `AssumeRole` into the
    project role (verification xxvi). As a member the same day (6f 4.3), the governance manager's portal
    session ran as `governed-lake`'s project role in Data Governance, where the Data OU's `DenyUserCompute`
    refused Athena's `StartQueryExecution` to every principal, so the door is shut there; and as
    `eighth-experimentation`'s in Sandbox, where that user has been a `PROJECT_CONTRIBUTOR` since
    2026-11-14 (Stage 19 decision 5), opening its query editor with no query; Sandbox has no Athena deny.
21. **No `datazone:` policy constrains the Interactive OU, where the domain's account association is a
    cross-account surface.** The association shares the Data Governance domain into Sandbox under
    `AWSRAMPermissionsAmazonDatazoneDomainExtendedServiceAccess`, 152 actions at version 10 against the
    default permission's 111 (measured 2026-08-21; version 14 since 2026-11-21, `SUP-360`), `AddPolicyGrant`,
    `RemovePolicyGrant`, `CreateProject`, `DeleteProject`, `DeleteEnvironmentBlueprintConfiguration` and
    `GetDomainExecutionRoleCredentials` (credentials for a role in the domain account) among them
    (`SUP-147`). The ceiling is not negotiable: `datazone:Domain` takes no customer-managed permission
    (read 2026-08-21), and RAM's page also allows sharing a domain outside its organization, which this
    share does not do. It is a ceiling, not access (Lesson 28): the persona sets name `datazone:` only in
    `policies-approvers.tf`, the Interactive OU carries no `datazone:` statement, and the D13 boundary does
    not narrow `datazone:`, so a blueprint-authored role there is bounded by AWS's permission and AWS's
    policies alone (Lesson 18). The lever left is an SCP naming the governance verbs, and the reading of
    2026-08-26 in Sandbox (every policy on the Tooling stack's roles and the `sagemaker/` slice's two
    service roles: five roles, eleven AWS-managed documents, no inline policy;
    [Stage 6a](stages/stage-06a-unified-studio.md) step 2.5) takes a blanket deny off the menu:

    | Verb | In AWS's policies | What a blanket deny breaks |
    |---|---|---|
    | `AddPolicyGrant`, `RemovePolicyGrant` | absent | this estate's applies and destroys: `sagemaker-prereqs`' `CREATE_ENVIRONMENT_FROM_BLUEPRINT` grants (`grants.tf`) call them from each member account |
    | `DeleteEnvironmentBlueprintConfiguration` | absent | a `sagemaker/` slice's destroy, as `InfrastructureAccess` |
    | `GetDomainExecutionRoleCredentials` | present: `SageMakerStudioProjectUserRolePolicy` v74, `DataZoneUserPermissions`, on the domain named by the role's `AmazonDataZoneDomain` tag | every project, since every project role holds it |

    All four are a recorded ceiling with no blanket deny. A deny with a principal condition (`ArnNotLike`
    over `AWSReservedSSO_InfrastructureAccess_*` and `datazone_usr_role_*`) would reach nothing, since the
    persona sets carry no `datazone:` action outside `policies-approvers.tf`: attached and never exercised
    (Lesson 20). The decision is the user's; the recommendation on record is to write the ceiling down and
    attach nothing, the record including `SageMakerStudioProjectRoleMachineLearningPolicy`'s
    `datazone:*Compute*`, `CreateAsset*`, `List*` and `Search*` on `*`, the widest `datazone:` reach in the
    account (`SUP-176`). A custom Tooling blueprint (since 2026-10-09) would make a project role's policies
    this repository's text; [Stage 18](stages/stage-18-staging-deployment-project.md) decision 1 weighed it
    and took AWS's `Tooling` (2026-10-19), and whether the Sandbox profiles move to one is part of this
    question.
22. **Nothing in this repository notices when AWS revises a managed policy this design leans on.** What a
    project role, and any credential vended from it, may do is AWS's text, revised on AWS's schedule:
    `SageMakerStudioProjectUserRolePolicy` (`DomainS3BucketPermissions`, the project's path in
    `awsds-<env>-smus-projects` by principal-tag substitution, which carries
    `terraform-modules/sagemaker-prereqs/s3.tf`'s "the bucket name is free" argument, and
    `DomainS3BucketKmsPermissions`, the project key), `SageMakerStudioProjectRoleMachineLearningPolicy`
    (the `S3AG*` and `ConsumerS3AGPermission` Access Grants statements),
    `SageMakerStudioBedrockKnowledgeBaseServiceRolePolicy`, and
    `SageMakerStudioProjectProvisioningRolePolicy`, whose `GetS3GenAI` statement allows the provisioning
    role `s3:GetObject` and `s3:GetObjectVersion` on `*/dzd*/*/genAI/*` in any bucket of its account.
    `s3-read-write/`'s laptop path into project storage is authorized by the first two
    policies' S3, KMS and Access Grants statements. AWS emits no CloudTrail event for a revision, so the
    only instrument is a pull, `iam get-policy` (`DefaultVersionId`, `UpdateDate`) and
    `get-policy-version`, against a stored (version, document hash) pair, failing when it moves so that
    somebody reads the diff. Revisions land every few weeks and AWS's reference pages lag IAM by hours
    (`SUP-005` carries the versions read; the diffs of v76, v47, v77, v48 and v85 are in
    [`upstream-releases.md`](upstream-releases.md), v82's in Stage 6a's log of 2026-08-26, v45's in Stage
    17's of 2026-10-17). The user role policy's v75 (2026-08-27) adds `glue:RefreshOAuth2Tokens` to two
    Glue connection statements; the provisioning policy's v84 (2026-10-12) adds a
    `DataZoneEnvironmentResources` statement (`datazone:*Connection`, `*DataSource`, `*SubscriptionTarget`
    on `*`), `glue:UpdateDatabase` beside `DeleteDatabase`, `datazone.amazonaws.com` as a pass-role target
    and `aws:cloudformation:*` tag keys on `EmrSCreate`. Pulled on 2026-11-14: the user role policy v77, the
    machine learning policy v48, the provisioning policy v85, the knowledge-base policy v9, with
    `GetS3GenAI`, `DomainS3BucketPermissions`, `DomainS3BucketKmsPermissions`, `S3AG*` and
    `ConsumerS3AGPermission` unchanged, so the claims above stand. Pulled again on 2026-12-04 in Sandbox:
    v77, v48 and v9 unmoved, and the provisioning policy v86 (2026-11-17), its `GetS3GenAI` the same as
    v85's; v86 adds the statement `EksPodIdentity` and folds `GetRole` and `SGRevoke` into other statements,
    removing no permission (its diff in `upstream-releases.md`). Every reading so far was a hand's pull.
    Undecided, the user's: which policies are in scope (these, or every AWS-managed policy a principal of
    the estate carries), where the pair is stored (`docs/AWS_STATE.md` the candidate), whether the check
    joins `./aws/studio.py` beside `US-8`, and what a failure means procedurally, since a revision cannot
    be refused. A project role a custom Tooling template creates would carry this repository's policies
    instead ([Stage 18](stages/stage-18-staging-deployment-project.md) decision 1).
23. **How the single egress and its proxy land on an estate built with per-account NAT gateways.** Closed
    2026-09-05 by [D38](decisions/D38-single-egress-hub.md) and built by
    [Stage 6c](stages/stage-06c-networking-hub.md): an explicit Squid proxy in `VPC-Networking` reached over
    VPC peering, the NAT gateways destroyed, the DNS firewalls kept to close the recursive resolver, and
    the VPN client resolving in a VPC that carries no compute-plane endpoint. The shapes priced and not
    taken are recorded in D38 (the interface endpoints centralized in the hub) and `docs/PRICING.md` (a
    Route 53 Resolver outbound endpoint).
24. **Should a SageMaker Unified Studio service role be a Lake Formation data lake administrator?**
    Nobody chose it (Lesson 17): an account's first project seats `awsds-<env>-smus-provisioning` and
    `awsds-<env>-smus-manage-access` in `DataLakeSettings.DataLakeAdmins` and sets
    `AllowFullTableExternalDataAccess` `true`, in Sandbox on 2026-08-22 (found 2026-08-26), and in Staging
    and Production since [Stage 19](stages/stage-19-smus-native-data-product.md) step 4.6's
    `create-project` (2026-11-11), by a full replace of each account's settings. A data lake administrator
    can grant itself anything in the local catalog, which in Sandbox holds the resource links to `raw` and
    `curated`, and the seats cannot simply be revoked: the SMUS create path was measured with them in
    place. The provisioning policy's v86 (2026-11-17) lets the provisioning seat create, associate to,
    disassociate from and delete RAM shares named `LakeFormation-*`. That is the share management of
    `AWSLakeFormationCrossAccountManager`, the policy Lake Formation asks of a cross-account grantor, bar
    `UpdateResourceShare` and `AssociateResourceSharePermission`; whether the seat completes a grant to
    another account is unmeasured ([`upstream-releases.md`](upstream-releases.md)).
    - **Terraform leaves them alone**: `consumer-data-v0.5.0` declares one create-time administrator and
      `ignore_changes` over the list, and `./aws/datalake.py` `DL-13` reads the list in Data Governance and
      Sandbox, failing when the `InfrastructureAccess` seat is missing (an account with no administrator
      sees an empty catalog) or a seat is neither it nor a SMUS service role, and noting the SMUS seats;
      `DL-14` reads the registrations.
    - **What the seats did**, from Sandbox's trail (2026-08-20 to 2026-10-17, the 142 Lake Formation and
      2,062 Glue events from 2026-09-12 re-read on 2026-10-17): the provisioning seat wrote the settings at
      the first project, registered each project's `dev/` scope and deregistered deleted projects', granted
      and revoked `DATA_LOCATION_ACCESS` on it and `DESCRIBE` on `default`, and created the projects'
      databases, each grant to `<account-id>:IAMPrincipals` and `arn:aws:identitystore:::user/*` under a
      `context.datazone.projectId` condition or to the manage-access role ([`docs/SMUS.md`](../SMUS.md) §S3
      item 1b). Neither seat touched `raw` or `curated`. The manage-access seat made one call, refused by its
      own identity policy, until `sagemaker-prereqs-v0.8.0` attached
      `AmazonDataZoneGlueManageAccessRolePolicy` v18 (applied in Sandbox 2026-10-20), whose `lakeformation:`
      grant and registration actions on `*` make it a working administrator. A subscription used no seat:
      Stage 18 7.2's, across accounts, was fulfilled by each side's project role (2026-10-22), and 6f 2.2's,
      inside Sandbox, by the publishing project's role, the manage-access role making no call (2026-11-22).

    Open: whether a permission narrower than an administrator seat would carry what the trail shows, in
    Sandbox and both targets.
25. **What expires in `awsds-<env>-smus-projects`, and who removes the storage of a project that no longer
    exists?** Since D19's revision this bucket is the derived zone, so this is the derived zone's own
    expiry (D19 practice (iii)); the bucket is `sagemaker-prereqs`', so a lifecycle rule is addable without
    touching the tree SMUS manages. Measured in Sandbox: no rule expires a current object (versioning, a
    90-day noncurrent rule and MPU abort are all the house module gives it), and deleting a project leaves
    its whole prefix, one orphan carrying a complete `.git` tree and a notebook (2026-08-26: five project
    prefixes against one live project; 2026-10-17: six against two). The bucket holds query results over
    governed data, the project's enforced Athena workgroup writing to `dev/sys/athena/`
    (`docs/GOVERNANCE.md`, §Persistence), beside working files and the `shared/` folder JupyterLab mounts.
    What has to be decided, the numbers being the user's:
    - **The expiry.** `awsds-<env>-derived`'s 30 days were written for query results; this bucket also
      holds what a person expects to find next week, so the expiry may have to be per scope,
      `dev/sys/athena/` a result location and `shared/` not.
    - **Who reaps an orphan.** A rule written from the live project list never sees a deleted project's
      prefix; SMUS offers no deletion hook, and `make down` stops apps and never touches project storage.
      If the expiry alone reaps, an orphan survives exactly that long with no principal accountable.
    - **Whether the workgroup's output location is ours to re-point.** An S3 lifecycle filter matches a
      literal prefix, so no single rule selects `<domain-id>/*/dev/sys/athena/` across projects: a
      per-scope expiry is one rule per project, or a re-point into a prefix that is expressible, verified
      against the API when the rule is written. The workgroup is blueprint-created, so a re-point is a
      reconciliation question too.

    Stage 11's data-event trail would say which scopes are re-read and which only accumulate. Related: the
    `scratch` prefix in [D19](decisions/D19-derived-zone.md), and Stage 16's `awsds-sandbox-lake`, the store
    whose persistence is the point.
26. **How does work produced in the derived zone reach Production, and what in SMUS carries it?** The
    mechanism is answered ([D41](decisions/D41-sagemaker-application.md), 2026-10-15): the repository holds
    the application; the SageMaker Unified Studio CI/CD CLI deploys it into the `dev` project (no `test`
    stage since 2026-11-11, [Stage 19](stages/stage-19-smus-native-data-product.md) decision 19 (c)) and
    makes the bundle the pipeline promotes; each target holds one deployment project since 2026-11-11
    (decision 6 (b)), into which the pipeline runs the CLI since release F (2026-11-16, pipeline #129); and
    what a space produces reaches the repository by `git` from the space (INT-13's accepted path, over
    INT-09's peering). A model trained in Sandbox is promoted and no target trains it
    ([Stage 10](stages/stage-10-orchestration-promotion.md) decision 22, 2026-11-17), measured in R2 on
    2026-11-23: `app-ml` `v0.1.0`'s register workflow proposed version 1 of `awsds-prod-model-app-ml` as
    Production's deployment project role, and its `production-approve` approved it. Open:
    - **The project repository**, which the Tooling configuration models and leaves off (measured
      2026-08-26, `get-project-profile`'s `resolvedParameters`, both profiles alike):

      | parameter | value | editable |
      |---|---|---|
      | `gitConnectionArn` | `""` | **false** |
      | `gitFullRepositoryId` | `""` | true |
      | `gitBranchName` | `""` | true |
      | `isNewGitRepository` | `""` | true |
      | `enableProjectRepositoryAutoSync` | `"false"` | true |

      `gitConnectionArn` is the blueprint template's to lock, so the profile must carry the connection; the
      profiles carried none on that reading, and INT-13's connection is not built (the user's decision of
      2026-10-26), so the editable fields are moot. On, the scientist's folder becomes a working tree
      synced to GitLab, an egress channel whose sync identity, the project role or the person, is
      unmeasured; off, promotion is a hand-run `git` in the space, the path in use. Turning it on is the
      user's call. Whether the service refuses a change of `gitConnectionArn` is unreadable from the
      schema: `AWS::DataZone::ProjectProfile` is `FULLY_MUTABLE` with only `DomainIdentifier` and
      `UseDefaultConfigurations` create-only and no git property, so the ARN is a parameter override inside
      `EnvironmentConfigurations` (read 2026-10-17).
    - **A dependency installed in a running JupyterLab is not in the image**, so D17's *"promote only the
      code"* holds only where the runtime is identical by construction.
    - **Whether the derived zone is deliberately a dead end.** If nothing promotable leaves the project
      path except through a repository CI reads, that is stated as a property, which makes the auto-sync
      flag the one hole to reason about.

    `ListConnections` at project scope is denied to `InfrastructureAccess` (measured 2026-08-26), so a live
    project's connections are enumerated by a project member. Related: [`docs/SMUS.md`](../SMUS.md) §S3
    item 2, and open questions 13 and 25.
27. **How does a project role get a grant the blueprint's policies lack, without an apply for each
    project?** The workflows grant is the case: a project whose workflow creates a processing or a Glue
    job needs statements the blueprint's managed policies lack
    ([`serverless-workflows.md`](runbooks/serverless-workflows.md) §G), and `sandbox/workflows/` attaches
    them to each role in `project_roles`, written by hand after the project exists (Stage 6i decision 6).
    `sandbox/bedrock/` keeps a list of the same kind, each deployment project's `studio/` slice one of its
    own, and `sandbox/warehouse/` a map of the projects it admits. The user asked on 2026-11-16 for a form
    that serves every project with no apply ([Stage 20's log](../log/log-stage-20-dbt-lineage.md)), and kept
    the lists for now on Claude's recommendation. IAM attaches a managed policy to one role at a time and
    SMUS mints a role per project; the managed Tooling blueprint has no parameter that adds a policy to a
    role it creates, its one setting for every role being the permissions boundary, which grants nothing
    (read 2026-11-16). The options, the user's, each unmeasured here:
    - **The slice discovers the roles by name**, `datazone_usr_role_*` under the D13 boundary, in place of
      the list: the hand-written line ends, and one apply per new project stays, since Terraform attaches
      only to a role that exists at plan.
    - **A function attaches the policy when a project role is created**: an EventBridge rule and a Lambda
      holding `iam:AttachRolePolicy` for the named policies, on roles under the boundary; no apply for a
      project, and the portal keeps creating projects. To find out: which event carries the creation in the
      estate's Region (whether IAM's `CreateRole` reaches a bus outside `us-east-1` is unread, and the
      Tooling stack's CloudFormation events are regional), what the function's role adds to the threat
      model (Lesson 67), and the window between creation and attachment.
    - **A custom Tooling blueprint**, whose template creates the project role in an Identity Center domain
      and names its policies. To find out: the template this domain needs, the boundary on a role it
      creates (INT-15), what keeping a template beside AWS's managed one costs (open questions 21 and 22),
      and whether projects created through the API alone, the only way such a profile creates them, are
      acceptable.
    - **The lists kept**: one line and one apply for each project and each grant.

    The form chosen serves every list but the warehouse's map, an admission being a choice made for one
    project. The gap behind the workflows grant is AWS's: its policies refuse the read an operator makes
    before it creates a job and, for a processing job, the tag the create carries, and a revision that
    closes it ends the question for that grant ([`upstream-releases.md`](upstream-releases.md) reads them).
    Sandbox holds no Premium Support subscription (read 2026-11-14, Stage 19 decision 17 (d)), so no case
    reports it from here. One candidate is unmeasured: a role the customer provides at the project's
    creation, the CI/CD CLI manifest's `project.role.arn` (`SUP-375`) and `CreateProject`'s
    `--project-execution-role` (read 2026-11-17), while AWS's page on IAM-based domains says an Identity
    Center domain uses the project role. A create is the only probe, read at the creation of a project
    that is wanted, never one made for it.

---

*Plan core: [GENERAL_PLAN.md](../GENERAL_PLAN.md) · Decisions: [docs/plan/decisions/INDEX.md](decisions/INDEX.md) · Stages: [docs/plan/stages/INDEX.md](stages/INDEX.md)*
