
# References

## Tools

- AWS Console login: <https://aws.amazon.com/>.

- Installing the `aws` client: <https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html>.

- Installing `terraform`: <https://developer.hashicorp.com/terraform/install>.

- uv: <https://docs.astral.sh/uv/>. Installs the two Python gates below at the versions `CLAUDE.md`
  pins, and runs every script in this repository: they are Python 3 on the project in `pyproject.toml`,
  and their `#!/usr/bin/env -S uv run --quiet` shebang makes `uv run` resolve the pinned interpreter
  (`.python-version`) and the locked environment (`uv.lock`) per invocation. The project and
  script-running model: <https://docs.astral.sh/uv/guides/projects/>.

- `ruff`: <https://docs.astral.sh/ruff/>. Linter and formatter for the repository's Python, a dev-only
  dependency of the uv project; `pre-commit` runs it through `uv run`, so the gate binds to the locked
  version rather than to whatever is on PATH.

- PyYAML: <https://pypi.org/project/PyYAML/>. Parses the GitLab CI files for
  `scripts/check-gitlab-ci.py`, a dev-only dependency like `ruff`, locked at 6.0.3 on 2026-10-14. Its safe
  loader refuses an unknown tag, so GitLab's `!reference` gets a constructor of its own.

- `pre-commit`: <https://pre-commit.com/>. The hook collection the repository configures is
  `antonbabenko/pre-commit-terraform`: <https://github.com/antonbabenko/pre-commit-terraform>. The
  `terraform_validate` argument is `--tf-init-args=`, not `--init-args=` (Stage 2 step 6.4).

- `checkov`: <https://www.checkov.io/>. The policy gate of Stage 2 step 6.5; suppressions are inline
  `# checkov:skip=CKV_...` with a reason, never a global exclusion.

- `tflint`: <https://github.com/terraform-linters/tflint>, with the AWS ruleset
  <https://github.com/terraform-linters/tflint-ruleset-aws>. A Go binary with no Python or Homebrew
  path: on a machine without `brew`/`go`/`npm` it is a release download plus a checksum check.

- AWS Pricing Calculator: <https://calculator.aws/>.

- AWS Price List bulk API, offer index (all service codes): <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/index.json>. Per service and Region: `offers/v1.0/aws/<serviceCode>/current/<region>/index.json`; the Regions a service is offered in: `offers/v1.0/aws/<serviceCode>/current/region_index.json`. Public, no credentials required; the source of every rate in `docs/PRICING.md`.

- AWS CodeArtifact endpoints and quotas (CodeArtifact is not available in `sa-east-1`): <https://docs.aws.amazon.com/general/latest/gr/codeartifact.html>.

- etl-cookbook-tutorial: <https://github.com/felipenoris/etl-cookbook-tutorial>.

- `awsds-workflows`: <https://github.com/felipenoris/awsds-workflows>. Renders a serverless workflow's
  definition and packages its tasks' code; installed by git URL from `main`, never by name, and since
  2026-10-12 the tool of `docs/plan/runbooks/serverless-workflows.md` (§T). Its documentation, in
  Portuguese, read 2026-10-12 at `937a66a` and `3499530`: <https://felipenoris.github.io/awsds-workflows/>;
  its section *O plano do Terraform* read 2026-10-24 at `ff25eae`. Its PR #23, merged 2026-10-24 as
  `ff25eae`, writes Stage 10 2.3's rules (2c), `lint-plan`, and (6), and the `manifest` rule's refusal of
  a glob include: <https://github.com/felipenoris/awsds-workflows/pull/23>. Its PR #25, merged
  2026-11-12 as `196acee`, makes the `manifest` rule admit `content.catalog` with `skipPublish` true and no
  `assets.access` (Stage 19 item 23): <https://github.com/felipenoris/awsds-workflows/pull/25>. Its PR #29,
  merged 2026-11-21 as `4401f91`, `main`'s head on 2026-11-23, makes the rule `operador` refuse the native
  notebook operator (Stage 8 5.6); `app-dbt`, `app-ml` and `app-genai` pin it:
  <https://github.com/felipenoris/awsds-workflows/pull/29>. Its PR #30, merged 2026-11-24 as `8b14f6d`,
  leaves network isolation to the task in the rules `treino` and `modelo` (Stage 11 7.5):
  <https://github.com/felipenoris/awsds-workflows/pull/30>. Its PR #31, opened 2026-11-24, dates Stage 11
  7.4's applies in the package's guide, lab notes and memory:
  <https://github.com/felipenoris/awsds-workflows/pull/31>.

- `aws s3api copy-object` CLI reference, AWS CLI 2.43.2, read 2026-12-03 (Stage 12 step 11.2.2, `SUP-499`):
  `--copy-source` *"The value must be URL-encoded."*, while the CLI encodes the value itself:
  <https://docs.aws.amazon.com/cli/latest/reference/s3api/copy-object.html>.

## Organization and identity

- AWS Control Tower: <https://docs.aws.amazon.com/controltower/latest/userguide/what-is-control-tower.html>.

- AWS Control Tower endpoints by Region (used to check `sa-east-1` availability): <https://docs.aws.amazon.com/general/latest/gr/controltower.html>.

- Regional differences for AWS Control Tower functionality: <https://docs.aws.amazon.com/controltower/latest/userguide/regional-differences.html>.

- AWS Control Tower drift (read 2026-12-03, for Stage 1d verification iv): the daily scan covers the
  managed SCPs, RCPs and declarative policies, a managed SCP's identifier beginning with `aws-guardrails`,
  and the page names no scan of a customer's own SCP:
  <https://docs.aws.amazon.com/controltower/latest/userguide/drift.html>.

- AWS Organizations - Service Control Policies: <https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html>.

- AWS Organizations - Resource Control Policies (RCPs): <https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_rcps.html>.

- AWS Organizations - Tag policies: <https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_tag-policies.html>.

- AWS Organizations - Declarative policies: <https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_declarative.html>.
  Read for Stage 1c step 7.8; three facts the battery's shape depends on. (i) *"Declarative policies
  are enforced in the service's control plane"*, not in authorization: they name no policy id, emit no
  *"explicit deny"* wording, and govern service-linked roles, which SCPs and RCPs do not. A dry run
  stops after authorization and reports `DryRunOperation` whether or not the policy is attached, so
  `--phase decl`'s probes carry no `--dry-run`. (ii) Detaching rolls each attribute back to its
  previous state. (iii) With no custom `exception_message`, AWS supplies *"This action is denied due
  to an organizational policy in effect"*, so the message is the attribution; the driver reports
  `custom-message` or `AWS-default-msg`. Not on the page, measured 2026-08-14: a successful read of a
  managed attribute echoes the same message — `ec2 get-instance-metadata-defaults` returns rc=0 with
  `"ManagedBy": "declarative-policy"` and the custom text in `"ManagedExceptionMessage"` — so only the
  exit code separates enforcement from confirmation, and `classify` gates both declarative branches
  on it. The page names no management-account exemption, unlike the SCP and RCP pages, so a root
  attach is expected to reach Management; `./aws/declarative-ec2.py -` run there is the only way to
  find out.

- AWS Service Reference Information — the machine-readable list of every IAM action a service
  publishes, one JSON per service at
  `https://servicereference.us-east-1.amazonaws.com/v1/<service>/<service>.json`, indexed at
  <https://servicereference.us-east-1.amazonaws.com/>:
  <https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_service-reference.html>. Used in
  Stage 1c step 7.6 for verification (viii): the only source that says what an action is called today,
  and readable by a script. Gap measured 2026-08-13 (decision 5): it maps `aws:RequestTag` to none of
  EC2's 793 actions while declaring the key in EC2's top-level `ConditionKeys`, where S3 maps it on 11
  of 180 actions and RDS on 35 of 169. A negative answer from this file is evidence only when the same
  service answers positively elsewhere (Lesson 13); for EC2, use the Service Authorization Reference
  page or a probe.

- AWS Security Reference Architecture (SRA): <https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture/welcome.html>.

- Building a data perimeter on AWS (whitepaper): <https://docs.aws.amazon.com/whitepapers/latest/building-a-data-perimeter-on-aws/building-a-data-perimeter-on-aws.html>.

- AWS Control Tower Account Factory for Terraform (AFT): <https://docs.aws.amazon.com/controltower/latest/userguide/aft-overview.html>.

- Provision and manage accounts with Account Factory (the `SSOUserEmail` may be an existing Identity Center user; changing it later creates a *second* user and leaves the first): <https://docs.aws.amazon.com/controltower/latest/userguide/account-factory.html>.

- Provisioning an account in Account Factory, field by field (`SSOUserEmail` gets administrative access to the vended account; `AccountEmail` must not already belong to an AWS account): <https://docs.aws.amazon.com/controltower/latest/userguide/provision-as-end-user.html>.

- Permissions required for provisioning accounts (`AWSServiceCatalogEndUserFullAccess`, and *"you cannot be signed in as the Root user"* — why Account Factory refuses root, D33): <https://docs.aws.amazon.com/controltower/latest/userguide/provision-and-manage-accounts.html>.

- Identity and access management in AWS Control Tower (root user vs. IAM Identity Center user, and what authenticates a Control Tower operation): <https://docs.aws.amazon.com/controltower/latest/userguide/auth-access.html>.

- Recommendations for setting up groups, roles and policies in AWS Control Tower: <https://docs.aws.amazon.com/controltower/latest/userguide/roles-recommendations.html>.

- Removing an Account Factory portfolio and product from Service Catalog (the portfolio/principal model behind the Account Factory access error): <https://docs.aws.amazon.com/controltower/latest/userguide/controltower-walkthrough-cleanup-account-factory.html>.

- IAM Identity Center groups for AWS Control Tower — which group gets which permission set in which account: `AWSControlTowerAdmins` = administrator on Management, Log Archive *and* Audit, plus `AWSOrganizationsFullAccess` on member accounts; `AWSAccountFactory` = `AWSServiceCatalogEndUserAccess` on Management only; only `AWSControlTowerAdmins` members reach the Control Tower console: <https://docs.aws.amazon.com/controltower/latest/userguide/sso-groups.html>.

- AWS IAM Identity Center: <https://docs.aws.amazon.com/singlesignon/latest/userguide/what-is.html>.

- IAM Identity Center's delegated administrator and the ARN of a provisioned role (read 2026-12-03, for
  `SUP-515` and the SCP battery's `aws:PrincipalArn` form): a permission set used for access to
  the management account is modified only from the management account, and the page says nothing of
  that set's assignments in other accounts; a provisioned role's ARN is
  `arn:aws:iam::<account>:role/aws-reserved/sso.amazonaws.com/<region>/AWSReservedSSO_<set>_<suffix>`,
  without the Region segment when the identity source is in `us-east-1`:
  <https://docs.aws.amazon.com/singlesignon/latest/userguide/delegated-admin.html>,
  <https://docs.aws.amazon.com/singlesignon/latest/userguide/referencingpermissionsets.html>.

- Working with IAM Identity Center and AWS Control Tower (the default directory, its groups and permission sets, and the delegated-administration caveat): <https://docs.aws.amazon.com/controltower/latest/userguide/sso.html>.

- Disabling an IAM Identity Center user (the mechanism D33 cited; D34 withdrew the retirement of `AWS Control Tower Admin`, so no user in this design is scheduled for disabling): <https://docs.aws.amazon.com/singlesignon/latest/userguide/disableuser.html>.

- `ListAccountAssignmentsForPrincipal` — every assignment of one user or group in one call, the reading behind `SUP-017`; the page says it *"must be called from the management account"*, and it answered from the Identity Center delegated administrator on 2026-10-18 (Stage 14): <https://docs.aws.amazon.com/singlesignon/latest/APIReference/API_ListAccountAssignmentsForPrincipal.html>.

- IAM OIDC identity providers (the issuer's discovery/JWKS URL must be publicly reachable — relevant to Stage 8 with a private GitLab): <https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_providers_create_oidc.html>.

- AWS global condition context keys (`aws:ViaAWSService`, `aws:PrincipalIsAWSService`, `aws:SourceIp` caveats; read again 2026-12-03 for the SCP battery: for a role, `aws:PrincipalArn` holds the role's ARN, never an assumed-role session's): <https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.html>.

- Data perimeter policy examples (aws-samples — reference implementations of the §4.2 SCPs/RCPs/endpoint policies with the service carve-outs): <https://github.com/aws-samples/data-perimeter-policy-examples>.

- S3 condition keys, including `s3:signatureAge` (limits the lifetime of presigned URLs): <https://docs.aws.amazon.com/service-authorization/latest/reference/list_amazons3.html>.

- Block public access for EBS snapshots — free, account-level and Regional, settable org-wide only
  through a declarative policy (and then no longer changeable inside the account). *"Block public
  access for snapshots does not prevent private snapshot sharing"* (Stage 1c step 7.8), which is why
  the cross-account share is denied by SCP in 7.5. It does not cover EBS-backed AMIs, which need block
  public access for AMIs separately:
  <https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/block-public-access-snapshots.html>.

- Block public access for AMIs and the EC2 serial console's account setting (read 2026-12-03, for
  Stage 1c step 7.8's readings before the declarative policy): AMI block public access is on by default
  for a new account and for an existing account that had no public AMI from 2023-07-15, and serial
  console access is off at the account level until it is enabled:
  <https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/block-public-access-to-amis.html>,
  <https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configure-access-to-serial-console.html>.

- IAM Access Analyzer — the six capabilities, and the three facts D6 and `docs/plan/architecture.md`
  §4.2 depend on: the resource-type list for external access (it includes EBS and RDS snapshots, EFS,
  Lambda and SNS, none of which any RCP covers), the narrower list for internal access (S3, RDS
  snapshots, DynamoDB — no EFS, no catalog), and an external-access analyzer analyzing only its own
  Region while unused access does not:
  <https://docs.aws.amazon.com/IAM/latest/UserGuide/what-is-access-analyzer.html>. The billing
  dimensions are on the same page — per principal-month for unused access, per resource-month for
  internal access, per request for custom policy checks — and measured 2026-08-17 (`docs/PRICING.md`
  §6: internal USD 9.00/resource-month, unused 0.20, checks 0.002). The pricing page,
  <https://aws.amazon.com/iam/access-analyzer/pricing/>, adds that internal/unused analyzers are
  charged once during setup and then monthly on the first, not prorated. Creating the internal
  analyzer — org zone of trust from the delegated administrator, one org-level internal analyzer per
  organization, resources by exact ARN (S3 bucket ARNs only, no prefixes):
  <https://docs.aws.amazon.com/IAM/latest/UserGuide/access-analyzer-create-internal.html>.

- IAM Access Analyzer and the RCPs (read 2026-10-17, Stage 11 2.1.1, `TM-21`). An external finding's
  `resourceControlPolicyRestriction` reads `APPLICABLE` where *"There is an RCP present in the
  organization but IAM Access Analyzer does not include it in the evaluation of effective
  permissions"*, and of `APPLIED` the page says *"This restriction is not currently available for
  external access findings"*, so a finding stands where an RCP denies the access:
  <https://docs.aws.amazon.com/access-analyzer/latest/APIReference/API_ExternalAccessDetails.html>.
  For a KMS key the analyzer *"analyzes the key policies and grants applied to a key"* and reports a
  `kms:CallerAccount` condition naming an account other than the zone of trust; the page says nothing
  of `aws:PrincipalOrgID` on a key:
  <https://docs.aws.amazon.com/IAM/latest/UserGuide/access-analyzer-resources.html>. The filter keys
  list `condition.aws:PrincipalOrgID` and `condition.kms:CallerAccount` among a finding's fields, and
  do not say how a condition is weighed against the zone of trust:
  <https://docs.aws.amazon.com/IAM/latest/UserGuide/access-analyzer-reference-filter-keys.html>.
  The Tooling blueprint's key permissions (read 2026-10-18, `TM-21`) give
  `GrantKMSPermissionsForAllProjectRoles` and `AllowCreateGrantForProjectRoles` with
  `"Principal": {"AWS": "*"}` and no account or organization condition, and name neither Access
  Analyzer nor public access:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/sagemaker-unified-studio-provisioned-resources-key-permissions.html>.

- IAM root user (including centralized root access management for member accounts): <https://docs.aws.amazon.com/IAM/latest/UserGuide/id_root-user.html>.

- IAM permissions boundaries: <https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html>.

- The IAM policy simulator (read 2026-10-18, for Stage 6h steps 5.3 and 5.4): it evaluates identity
  policies, a permissions boundary and the SCPs in scope, their condition keys and resource scoping
  included, reports an SCP's verdict without its statement, and supports no RCP. It populates the
  principal keys `aws:PrincipalAccount`, `aws:PrincipalId`, `aws:PrincipalType`, `aws:Type`,
  `aws:UserId` and `aws:UserName` and the three `aws:PrincipalOrg*` keys; every other key is the
  caller's to supply. Measured the same day, the SCP evaluation read `aws:PrincipalArn` as the role's own
  ARN when the context gave none:
  <https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_testing-policies.html>.

- Granting a user permissions to pass a role (`iam:PassRole`): <https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_passrole.html>.

- `aws organizations` CLI reference (the calls `aws/list-identities.py` uses to walk the OU tree and list the accounts): <https://docs.aws.amazon.com/cli/latest/reference/organizations/>.

- `aws sso-admin` CLI reference (Identity Center *entitlements*: instances, permission sets, assignments): <https://docs.aws.amazon.com/cli/latest/reference/sso-admin/>.

- `aws identitystore` CLI reference (Identity Center *people*: users, groups, memberships - the other side of the identity seam): <https://docs.aws.amazon.com/cli/latest/reference/identitystore/>.

- Account Management: trusted access and `PutAccountName` — Stage 6b step 3's two prerequisites (read
  2026-09-05). Enabling trusted access *"allows the administrator of the management account to modify
  the information and metadata … specific to each member account"*, is performable only from the
  management account, and requires all features enabled; after it, *"you can use the `accountID`
  parameter in those Account Management API operations that support it"*, from the management account
  or a delegated administrator. `put-account-name` needs the `account:PutAccountName` permission, takes
  a name of 1-50 characters matching `[ -;=?-~]+`, and the management account cannot pass its own
  `--account-id`. No propagation delay is documented, so the name is read back rather than the call
  re-issued: <https://docs.aws.amazon.com/accounts/latest/reference/using-orgs-trusted-access.html>
  and <https://docs.aws.amazon.com/cli/latest/reference/account/put-account-name.html>.

- Control Tower account auto-enrollment — the second of Stage 6b step 0.5's two switches (read
  2026-09-05). The opt-in is the landing zone's `remediationTypes` field set to the single value
  `INHERITANCE_DRIFT`, a top-level field of `GetLandingZone`'s response rather than a key inside the
  manifest, so `aws/cloudshell/management-landing-zone-drift.sh` reads it without parsing the manifest
  (whose schema is unpublished). It needs landing zone 3.1 or later and is set through the console
  settings page or `CreateLandingZone`/`UpdateLandingZone`. An account moved with the Organizations
  API or console into a registered OU "automatically receives baseline resources and controls from
  that OU", and the source OU's are removed, instead of raising inheritance drift. Three limits decide
  Stage 6b step 3.4: it is not retroactive (only accounts moved after the opt-in); it "does not
  create, modify, or terminate AWS Service Catalog provisioned products", so an Account Factory
  account's provisioned product keeps the old OU and the old name until somebody updates it; and the
  account "may show *Moved member account* drift" when the source and destination OUs differ in
  configuration, as `Interactive` and `Workloads` do. Enrollment is eventually consistent, "a few
  minutes, up to several hours":
  <https://docs.aws.amazon.com/controltower/latest/userguide/account-auto-enrollment.html>,
  <https://docs.aws.amazon.com/controltower/latest/userguide/configure-auto-enroll.html> and
  <https://docs.aws.amazon.com/controltower/latest/APIReference/API_GetLandingZone.html>.

- The Account Factory and account-closure readings behind D34's ladder and its item 4 (read 2026-10-20, for
  Stage 14):
  - *The product and its keys*: `ProvisionProduct`'s sample input names `AccountEmail`, `AccountName`,
    `ManagedOrganizationalUnit`, `SSOUserEmail`, `SSOUserFirstName` and `SSOUserLastName`, the OU's value
    now `OU_NAME (OU_ID)` where it was `OU_NAME`:
    <https://docs.aws.amazon.com/controltower/latest/userguide/automated-provisioning-walkthrough.html>.
    The console procedure names the product `AWS Control Tower Account Factory`, wants an `AccountEmail` no
    AWS account uses, and forbids TagOptions, notifications and a resource plan:
    <https://docs.aws.amazon.com/controltower/latest/userguide/provision-as-end-user.html>; its portfolio is
    `AWS Control Tower Account Factory Portfolio`:
    <https://docs.aws.amazon.com/controltower/latest/userguide/controltower-walkthrough-cleanup-account-factory.html>.
    The product's own parameters, the binding reading, come from `DescribeProvisioningParameters`:
    <https://docs.aws.amazon.com/servicecatalog/latest/dg/API_DescribeProvisioningParameters.html>.
  - *Who provisions*: the requester holds `CreateAccount` and `DescribeCreateAccountStatus`, at most five
    account operations run at once, and the target OU has `AWSControlTowerBaseline` enabled:
    <https://docs.aws.amazon.com/controltower/latest/userguide/provision-and-manage-accounts.html>. A
    Lambda function that provisions needs, beside `AWSServiceCatalogEndUserFullAccess`, `sso:` and
    `sso-directory:` actions on `*` and `controltower:CreateManagedAccount`; Control Tower has
    `CreateAccount` name the role it creates `AWSControlTowerExecution`:
    <https://docs.aws.amazon.com/controltower/latest/userguide/roles-how.html>.
  - *What terminating does*: Service Catalog's *terminate* does not close the account; it leaves its OU
    and the landing zone: <https://docs.aws.amazon.com/controltower/latest/userguide/unenroll-with-sc.html>.
    Unenrolling removes what Control Tower provisioned, `AWSControlTowerExecution` included, moves the
    account to the root, and leaves the Account Factory SSO user's administrator access:
    <https://docs.aws.amazon.com/controltower/latest/userguide/unmanage-account.html>.
  - *The auto-enrollment rung*: a newly created account, which lands in the root, is enrolled once moved
    into a registered OU, and unenrolled by a move out:
    <https://docs.aws.amazon.com/controltower/latest/userguide/account-auto-enrollment.html>. Every enrolled
    account holds `AWSControlTowerExecution`:
    <https://docs.aws.amazon.com/organizations/latest/userguide/services-that-can-integrate-CTower.html>
    and <https://docs.aws.amazon.com/controltower/latest/userguide/awscontroltowerexecution.html>.
    Enrollment neither creates nor removes a VPC, the default one included, while an account Account
    Factory creates loses its default VPC:
    <https://docs.aws.amazon.com/controltower/latest/userguide/enroll-account.html>, in the governed Regions,
    and neither page ties that to the network configuration:
    <https://docs.aws.amazon.com/controltower/latest/userguide/vpc-concepts.html>; a default VPC has an
    internet gateway and a public subnet per Availability Zone, on `172.31.0.0/16`:
    <https://docs.aws.amazon.com/vpc/latest/userguide/default-vpc.html> and
    <https://docs.aws.amazon.com/vpc/latest/userguide/default-vpc-components.html>. `CreateAccount` and
    `MoveAccount` are the management account's alone; `CreateAccount` defaults `RoleName` to
    `OrganizationAccountAccessRole` and takes an address of 6 to 64 characters of 7-bit ASCII:
    <https://docs.aws.amazon.com/organizations/latest/APIReference/API_CreateAccount.html> and
    <https://docs.aws.amazon.com/organizations/latest/APIReference/API_MoveAccount.html>. The service
    reference gives `CreateAccount` no resource type and `MoveAccount` the account, OU and root ARNs, with
    no condition key: <https://servicereference.us-east-1.amazonaws.com/v1/organizations/organizations.json>.
    Re-registering an OU updates its enrolled accounts:
    <https://docs.aws.amazon.com/controltower/latest/userguide/nested-ous.html>.
  - *The Terraform resources*: `aws_servicecatalog_provisioned_product`, whose `name` and
    `notification_arns` force a replacement and whose delete is `TerminateProvisionedProduct`, retried with
    `IgnoreErrors` on failure (the provider's source at v6.69.1):
    <https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/servicecatalog_provisioned_product>
    and <https://github.com/hashicorp/terraform-provider-aws/blob/v6.69.1/internal/service/servicecatalog/provisioned_product.go>.
    `aws_organizations_account` removes the account from the organization on destroy unless
    `close_on_deletion` is set, and cannot read `role_name` back:
    <https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/organizations_account>.
    `prevent_destroy` does not protect a resource whose block is removed:
    <https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle>.
  - *Closing*: an Account Factory account is unenrolled before its close; closed while enrolled it reads
    *Suspended* and *Enrolled* and blocks its OU's re-registration for the 90 days:
    <https://docs.aws.amazon.com/controltower/latest/userguide/delete-account.html>. The post-closure
    period is 90 days, a closed member account counts toward the quota until it ends, and the address
    registered at closure can never be another account's primary e-mail:
    <https://docs.aws.amazon.com/accounts/latest/reference/manage-acct-closing.html>. `CloseAccount` goes
    through `PENDING_CLOSURE` to `SUSPENDED`, and after 90 days Management's event history records
    `AccountDepartedOrganization` with `departureMethod:CLEANED`:
    <https://docs.aws.amazon.com/organizations/latest/APIReference/API_CloseAccount.html> and
    <https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_accounts_close.html>. The quota
    table: a closed account counts until permanently closed, three close at once, 250 in 30 days below
    1,250 members, and a created account is removed after four days at the earliest:
    <https://docs.aws.amazon.com/organizations/latest/userguide/orgs_reference_limits.html>. Removing a
    created account takes a support plan, verified contacts and a payment method of its own:
    <https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_accounts_remove.html>. A member
    account's root address is changed from Management with `StartPrimaryEmailUpdate` and
    `AcceptPrimaryEmailUpdate`, under Account Management's trusted access:
    <https://docs.aws.amazon.com/accounts/latest/reference/manage-acct-update-root-user-email.html>.

- The IAM, KMS and STS readings behind Stage 9 pass 1's roles and alarm (read 2026-10-16):
  - *KMS alias authorization*: `kms:ResourceAliases` controls access to a key by its aliases, and an
    alias change can take up to five minutes to affect authorization, which bounds how soon after pass 3
    the job role's alias-matched key statement works:
    <https://docs.aws.amazon.com/kms/latest/developerguide/alias-authorization.md>; the KMS condition
    keys, `kms:ViaService` among them:
    <https://docs.aws.amazon.com/kms/latest/developerguide/conditions-kms.md>.
  - *The confused-deputy problem*, `aws:SourceAccount` in a service role's trust:
    <https://docs.aws.amazon.com/IAM/latest/UserGuide/confused-deputy.html>; AWS Support's answer quoted
    in a Prowler issue, that Glue sends no such key when it assumes a role, the reason
    `awsds-prod-job-exec`'s Glue statement carries no condition:
    <https://github.com/prowler-cloud/prowler/issues/2810>.
  - *STS endpoints*: a call to the global endpoint is recorded in `us-east-1`, the reason the debug
    role's trust pins `aws:RequestedRegion`:
    <https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp_region-endpoints.html>.
  - *A console role switch in CloudTrail*: the sign-in service's `SwitchRole` event and its
    `additionalEventData.SwitchTo`, from two published rules, neither read against this estate:
    <https://blog.serverworks.co.jp/how-to-set-up-eventbridge-for-switchrole-notifications> and
    <https://aws.amazon.com/blogs/security/how-to-audit-cross-account-roles-using-aws-cloudtrail-and-amazon-cloudwatch-events/>;
    IAM's page on the permissions to switch roles:
    <https://docs.aws.eu/IAM/latest/UserGuide/id_roles_use_permissions-to-switch.html>.

## Terraform

- Terraform S3 backend (including native state locking): <https://developer.hashicorp.com/terraform/language/backend/s3>.

- Terraform AWS provider: <https://registry.terraform.io/providers/hashicorp/aws/latest/docs>.

- `aws_vpc_peering_connection_accepter` — removing it from the configuration drops it from the state and never destroys the peering, which only the requester's `aws_vpc_peering_connection` deletes (`terraform-changes.md` Recipe E step 5b): <https://github.com/hashicorp/terraform-provider-aws/blob/main/website/docs/r/vpc_peering_connection_accepter.html.markdown>.

- `aws_organizations_organizational_units` — returns the direct children of one parent, which is why a single `for_each` over the root misses the nested `Sandboxes` OU (Stage 2 step 5.3): <https://registry.terraform.io/providers/hashicorp/aws/latest/docs/data-sources/organizations_organizational_units>.

- `aws_organizations_organizational_unit_descendant_organizational_units` — the recursive counterpart, given the root ID (Stage 2 step 5.3; confirmed against the pinned provider in Stage 2 verification (iv)): <https://registry.terraform.io/providers/hashicorp/aws/latest/docs/data-sources/organizations_organizational_unit_descendant_organizational_units>.

- Terraform `removed` block — how Stage 6c drops the transferred Elastic IP from Sandbox's state
  without releasing it (read 2026-09-05). Available since v1.7; the resource block is replaced by
  `removed { from = <address>  lifecycle { destroy = false } }`, which removes the resource from state
  and leaves it alone: <https://developer.hashicorp.com/terraform/language/block/removed>.

- `-input=false` on `terraform apply` and `destroy` (read 2026-10-11, measured 2026-10-12). The apply page
  says the flag also prevents the approval prompt, so a run without `-auto-approve` fails:
  <https://developer.hashicorp.com/terraform/cli/commands/apply>. The 1.15.8 source says otherwise. An
  S3-backend apply runs in the local backend, which asks for approval whenever `-auto-approve` is
  absent and the plan has changes, and reads stdin without consulting the flag; the flag gates only the
  prompts for unset variables, which come after the state lock is taken. `scripts/slices.py` (and
  `scripts/buildbox.py` until the buildbox retired) pass the flag on every apply and destroy on this reading.
  Measured on a local `terraform_data` resource: `apply -input=false` with no `-auto-approve` printed
  *"Only 'yes' will be accepted to approve"* and, given no answer, *"error asking for approval: EOF"*,
  applying nothing; so the source is right and a `make` target run without `AUTO=1` asks for a yes:
  <https://github.com/hashicorp/terraform/blob/v1.15.8/internal/backend/local/backend_apply.go>,
  <https://github.com/hashicorp/terraform/blob/v1.15.8/internal/backend/local/backend_local.go>,
  <https://github.com/hashicorp/terraform/blob/v1.15.8/internal/command/meta_backend.go>,
  <https://github.com/hashicorp/terraform/blob/v1.15.8/internal/command/ui_input.go>.

- The provider plugin cache (read 2026-10-12, for Stage 8 step 6.2): *"The plugin cache directory is not
  guaranteed to be concurrency safe. The provider installer's behavior in environments with multiple
  `terraform init` calls is undefined."* By default a cached package is used only if it matches a
  checksum in the lock file, so a module folder, which commits none, downloads its providers. The CI
  fills the cache one folder at a time on this reading:
  <https://developer.hashicorp.com/terraform/cli/config/config-file>.

- Terraform and its providers, read 2026-10-18 for `docs/plan/upstream-releases.md`: Terraform's
  releases `v1.15.9` to `v1.16.6` and `v1.17.0-rc2`, the PR adding `lifecycle { destroy = false }` and
  1.16.6's checksums: <https://github.com/hashicorp/terraform/releases>,
  <https://github.com/hashicorp/terraform/pull/38784>,
  <https://releases.hashicorp.com/terraform/1.16.6/terraform_1.16.6_SHA256SUMS>; the `aws` provider's
  releases `v6.61.0` to `v6.69.1` and the PR making `rotation_enabled` settable:
  <https://github.com/hashicorp/terraform-provider-aws/releases>,
  <https://github.com/hashicorp/terraform-provider-aws/pull/49659>; the `awscc` provider's releases
  `v1.99.0` to `v1.106.0`: <https://github.com/hashicorp/terraform-provider-awscc/releases>; the `aws`
  provider's open MWAA Serverless issue and PRs: <https://github.com/hashicorp/terraform-provider-aws/issues/45254>,
  <https://github.com/hashicorp/terraform-provider-aws/pull/49927>,
  <https://github.com/hashicorp/terraform-provider-aws/pull/49929>; the `aws-ia` SMUS module at `v0.2.1`
  (2026-08-17), which D26 does not consume: <https://github.com/aws-ia/terraform-aws-sagemaker-unified-studio/releases>.

- Terraform and its providers, read 2026-11-13 for `docs/plan/upstream-releases.md`: Terraform's releases
  `v1.16.7` and `v1.17.0` to `v1.17.2`, with the entries 1.17.0's notes cite for `-minimal-refresh` and for
  variables in provider requirements: <https://github.com/hashicorp/terraform/releases>,
  <https://github.com/hashicorp/terraform/issues/35290>, <https://github.com/hashicorp/terraform/issues/39153>;
  the `aws` provider's releases `v6.70.0` to `v6.73.0`, with the entries their notes cite for 6.73.0's fix of
  the TLS handshake timeouts of 6.71.0 and 6.72.0 and for the two fixes in resources the tree declares:
  <https://github.com/hashicorp/terraform-provider-aws/releases>,
  <https://github.com/hashicorp/terraform-provider-aws/issues/50816>,
  <https://github.com/hashicorp/terraform-provider-aws/issues/50626>,
  <https://github.com/hashicorp/terraform-provider-aws/issues/47190>; its MWAA Serverless PRs of the entry
  above, #49929 closed unmerged on 2026-11-09; the `awscc` provider's releases `v1.107.0` to `v1.110.0` and its
  generated documentation at `v1.110.0` for the workflow, the MLflow App, the project membership and the
  connection: <https://github.com/hashicorp/terraform-provider-awscc/releases>,
  <https://github.com/hashicorp/terraform-provider-awscc/blob/v1.110.0/docs/resources/mwaaserverless_workflow.md>,
  <https://github.com/hashicorp/terraform-provider-awscc/blob/v1.110.0/docs/resources/sagemaker_mlflow_app.md>,
  <https://github.com/hashicorp/terraform-provider-awscc/blob/v1.110.0/docs/resources/datazone_project_membership.md>,
  <https://github.com/hashicorp/terraform-provider-awscc/blob/v1.110.0/docs/resources/datazone_connection.md>;
  CloudFormation's template reference for the workflow and the MLflow App, with no `Environment` and no key:
  <https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mwaaserverless-workflow.html>,
  <https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sagemaker-mlflowapp.html>.

- The newest versions, read 2026-12-01 for `docs/plan/upstream-releases.md`: Terraform's releases through the
  GitHub API, <https://api.github.com/repos/hashicorp/terraform/releases>; both providers in the registry's API,
  <https://registry.terraform.io/v1/providers/hashicorp/aws>,
  <https://registry.terraform.io/v1/providers/hashicorp/aws/versions>,
  <https://registry.terraform.io/v1/providers/hashicorp/awscc>; the `aws` provider's module file,
  <https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/go.mod>; `awscc`'s changelog for
  1.107.0 to 1.111.0, <https://github.com/hashicorp/terraform-provider-awscc/blob/main/CHANGELOG.md>; PyPI's JSON for
  dbt-core, the parser, `dbt-athena`, `openlineage-dbt` and the CLI, <https://pypi.org/pypi/dbt-core/json> and
  its siblings by name.

- Terraform's `state pull`, `plan` and `apply` pages (read 2026-11-21, for the laptop's move to 1.17.2):
  `state pull` converts the state to the running binary's version before it prints it, and the `plan` and
  `apply` pages name no version for a saved plan file (`SUP-403`):
  <https://developer.hashicorp.com/terraform/cli/commands/state/pull>,
  <https://developer.hashicorp.com/terraform/cli/commands/plan>,
  <https://developer.hashicorp.com/terraform/cli/commands/apply>.

- `hashicorp/aws` 6.60.0's page for `aws_instance` (read 2026-11-22, in its source): `user_data` is
  described with no size limit, while the provider refuses more than 16,384 bytes at plan (`SUP-407`):
  <https://github.com/hashicorp/terraform-provider-aws/blob/v6.60.0/website/docs/r/instance.html.markdown>.

- `hashicorp/aws`'s provider page and its `aws_instance` page at `main` (read 2026-12-03, for
  `SUP-514`): `max_retries`, 25 by default, retries throttled requests and transient failures with
  exponentially growing delays, and neither page names a capacity error; `aws_instance`'s `create`
  timeout defaults to 10 minutes:
  <https://github.com/hashicorp/terraform-provider-aws/blob/main/website/docs/index.html.markdown>,
  <https://github.com/hashicorp/terraform-provider-aws/blob/main/website/docs/r/instance.html.markdown>.

- Terraform's `show` page, the JSON output format and the S3 backend page (read 2026-11-22, for `make
  status`'s state reads; the last two to about 40,000 of their 50,000 characters, the rest through a
  summary): none states what `show -json` prints for an empty or absent state, or what a key holding no
  object does (`SUP-457`): <https://developer.hashicorp.com/terraform/cli/commands/show>,
  <https://developer.hashicorp.com/terraform/internals/json-format>,
  <https://developer.hashicorp.com/terraform/language/backend/s3>.

- Terraform's `destroy` and state pages, and the S3 backend page's IAM note (read 2026-12-03, for the
  Stage 2 and Stage 6b readings of a destroyed slice's state): neither of the first two says what a
  destroy leaves in the backend or whether `data` entries stay in a state; the S3 backend page says
  `s3:DeleteObject` is not needed on the state file because Terraform does not delete it:
  <https://developer.hashicorp.com/terraform/cli/commands/destroy>,
  <https://developer.hashicorp.com/terraform/language/state>,
  <https://developer.hashicorp.com/terraform/language/backend/s3>.

- The S3 backend's client in Terraform v1.17.2's source (read 2026-12-02, Stage 12 decision due 6):
  `encrypt = true` without `kms_key_id` writes the state and its lock file with `ServerSideEncryption`
  `AES256`, and `encrypt = false` sends no header, leaving the bucket's default (`SUP-491`):
  <https://github.com/hashicorp/terraform/blob/v1.17.2/internal/backend/remote-state/s3/client.go>.

- The `aws` provider's key policy write in its source on `main`, and the pages of `aws_kms_key` and
  `aws_kms_key_policy` (read 2026-12-04 through a page-reading agent, Stage 17 10.7): `updateKeyPolicy` waits
  in `waitKeyPolicyPropagated` for five consecutive `GetKeyPolicy` reads equivalent to the written policy,
  and neither page names the wait (`SUP-502`):
  <https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/internal/service/kms/key.go>,
  <https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/internal/service/kms/key_policy.go>,
  <https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/internal/service/kms/wait.go>,
  <https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/kms_key.html.markdown>,
  <https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/kms_key_policy.html.markdown>.
  KMS's eventual-consistency section, a change typically propagating within seconds and in some cases in
  several minutes: <https://docs.aws.amazon.com/kms/latest/developerguide/accessing-kms.html#programming-eventual-consistency>.

## Networking and access

- WireGuard: <https://www.wireguard.com/>.

- AWS Systems Manager Session Manager (SSH-less access to EC2): <https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html>.

- Configuring SSM Agent to use a proxy on Linux nodes (read 2026-12-03, for Stage 6c step 5.5): the
  page says HTTPS proxy servers are not supported for Session Manager:
  <https://docs.aws.amazon.com/systems-manager/latest/userguide/configure-proxy-ssm-agent.html>.

- Systems Manager's interface endpoints, `ssm`, `ssmmessages` and `ec2messages`:
  <https://docs.aws.amazon.com/systems-manager/latest/userguide/setup-create-vpc.html>; and the agent's
  move from `ec2messages:*` to `ssmmessages:*` from SSM Agent 3.3.40.0, with `ec2messages:*` served only in
  Regions launched before 2024:
  <https://docs.aws.amazon.com/systems-manager/latest/userguide/systems-manager-setting-up-messageAPIs.html>.
  Read 2026-12-01 through a search summary, for the endpoint evaluation that keeps `ec2messages` in
  `sandbox/egress` until a sitting reads the agent's traffic without it.

- Classmethod, two single-environment tests of that move, in Japanese:
  <https://dev.classmethod.jp/articles/vpcendpoint-ec2messages-not-required/> (2024: agent 3.3.40.0 or
  later needs no `ec2messages` endpoint) and
  <https://dev.classmethod.jp/articles/ssm-agent-ec2messages-communication-timing/> (2026-08-02: flow logs
  still showed traffic to the `ec2messages` endpoint on agent 3.3.4624.0, until the control channel moved
  to `ssmmessages`). Read 2026-12-01 through the same search summary.

- AWS Client VPN (documented alternative to WireGuard): <https://docs.aws.amazon.com/vpn/latest/clientvpn-admin/what-is.html>.

- Amazon VPC pricing (NAT gateway, endpoints, public IPv4 addresses): <https://aws.amazon.com/vpc/pricing/>.

- Amazon EC2 T4g instances in additional Regions: <https://aws.amazon.com/about-aws/whats-new/2023/06/amazon-ec2-t4g-instances-additional-regions>.

- Amazon MWAA in additional Regions: <https://aws.amazon.com/about-aws/whats-new/2024/05/amazon-mwaa-additional-regions/>.

- AWS PrivateLink / VPC endpoints: <https://docs.aws.amazon.com/vpc/latest/privatelink/what-is-privatelink.html>.

- Building a Scalable and Secure Multi-VPC AWS Network Infrastructure (whitepaper):
  <https://docs.aws.amazon.com/whitepapers/latest/building-scalable-secure-multi-vpc-network-infrastructure/welcome.html>.
  A reading recommendation, not yet read against this design, so nothing here rests on it. It is the
  closest published statement of the questions D5 and D6 answer for this estate: when a Transit
  Gateway earns its cost against peering, where centralised egress and centralised interface endpoints
  belong, and how DNS resolves across accounts that share them (the family Lessons 40-43 live in).
  Written for an estate larger than this one.

- Route 53 Resolver DNS Firewall: <https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver-dns-firewall.html>.
  Domain-list syntax (read 2026-08-22): the `*` must replace the entire leftmost label
  (`*prod.example.com` and `prod*.example.com` are both rejected), and it matches that label and every
  subdomain beneath it at any nesting depth, but not the apex — which is why every entry in
  `terraform-modules/vpc-egress/variables.tf` is written twice:
  <https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver-dns-firewall-user-managed-domain-lists.html>
  and <https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/DomainNameFormat.html>. Re-read
  2026-12-04: those rules are the second page's, for wildcard records in a hosted zone, and it never
  mentions DNS Firewall; the domain-list page and `UpdateFirewallDomains` say only that an entry may start
  with `*`, nothing on depth or the apex (`SUP-075`). The depth half was confirmed from inside the VPC on
  2026-08-22: `*.julialang.net` matched `us-west.pkg.julialang.net`, two labels deep. Neither page states
  that DNS Firewall evaluates the whole resolution chain — a listed name whose CNAME target is unlisted is
  blocked, and the Resolver query log reports that block against the queried name with the catch-all list
  id; established by paired probe on 2026-08-23 (Stage 6 step 4.3; Lesson 38).

- Route 53 Resolver DNS Firewall, the domain redirection rule setting (read 2026-08-23):
  <https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver-dns-firewall-rule-settings.html>.
  Chain evaluation is a per-rule setting with a default, not the service's behaviour:
  `INSPECT_REDIRECTION_DOMAIN` (the default this module had been taking) against
  `TRUST_REDIRECTION_DOMAIN`, which "verifies only the initial domain". Announced 2024-05:
  <https://aws.amazon.com/about-aws/whats-new/2024/05/amazon-route-53-resolver-dns-firewall-domain-redirection/>.
  The trust "only applies within a single DNS query transaction", and a client that queries a
  redirection target directly is evaluated "as an independent query with no trust context" — so
  trusting the chain does not make the CDN reachable. Mechanism:
  <https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver-dns-firewall-overview.html>; API
  field: <https://docs.aws.amazon.com/botocore/latest/reference/services/route53resolver/client/create_firewall_rule.html>.

- AWS Network Firewall stateful domain list rule groups — the L7 alternative priced in
  `docs/plan/architecture.md` §4.3a and not built (read 2026-08-23):
  <https://docs.aws.amazon.com/network-firewall/latest/developerguide/stateful-rule-groups-domain-names.html>.
  It matches the TLS SNI for HTTPS and the HTTP Host header for HTTP, so it never consults DNS and a
  CNAME chain is irrelevant to it. `TLS_SNI`, `HTTP_HOST` or both, per rule group; a leading `.` is its
  wildcard.

- AWS Network Firewall: <https://docs.aws.amazon.com/network-firewall/latest/developerguide/what-is-aws-network-firewall.html>.

- The Network account and its OU in the Security Reference Architecture (read 2026-08-23, for where
  the buildbox's egress belongs). The SRA puts a Network account in an Infrastructure OU for
  separation of duties rather than topology: it "isolates the networking services, configuration, and
  operation from the individual application workloads", and splits inbound from outbound into two
  VPCs because "the inbound network is generally considered higher risk"; a third, the inspection VPC,
  carries Network Firewall and hosts nothing else:
  <https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture/network.html>.
  The multi-account whitepaper names this project's use case as an Infrastructure-OU responsibility —
  "VPCs and network security stacks used for centralized internet traffic inbound and outbound
  proxying and filtering" — and licenses the estate's shape: peering "is best used when ... the number
  of VPCs to be connected is fewer than 10", and Transit Gateway is the default "but specific needs
  around cost, bandwidth, and latency might make VPC peering a better fit":
  <https://docs.aws.amazon.com/whitepapers/latest/organizing-your-aws-environment/infrastructure-ou.html>.

- Centralized egress — the principle, and AWS's cost caveat against its own pattern (read 2026-08-23).
  The principle: "a single, common entry point for all network traffic that is destined to the
  internet", where inspection sits and traffic is allowed "only to specified domains"; its "Best
  practices for securing egress traffic" list recommends starting in logging-only mode, which this
  project never did:
  <https://docs.aws.amazon.com/prescriptive-guidance/latest/transitioning-to-multiple-aws-accounts/centralized-egress.html>.
  The mechanism whitepaper: <https://docs.aws.amazon.com/whitepapers/latest/building-scalable-secure-multi-vpc-network-infrastructure/centralized-egress-to-internet.html>.
  The caveat, AWS arguing against centralization at small scale: "When you centralize NAT gateway
  using Transit Gateway, you pay an extra Transit Gateway data processing charge — compared to the
  decentralized approach of running a NAT gateway in every VPC ... keeping the NAT local in the VPC to
  avoid the Transit Gateway data processing charge might be a more cost-effective option":
  <https://docs.aws.amazon.com/whitepapers/latest/building-scalable-secure-multi-vpc-network-infrastructure/using-nat-gateway-for-centralized-egress.html>.
  Measured the same day from the Price List bulk API (`AmazonVPC`, offer file 2026-07-24): a TGW VPC
  attachment is USD 0.05/h in `us-west-2` (0.09 in `sa-east-1`) and data processed USD 0.02/GB in
  both, against USD 0.01/GB each way for VPC peering, which has no hourly fee.

- The explicit proxy reached by PrivateLink — the shape that needs no peering and no Transit Gateway
  (read 2026-08-23). A Squid fleet in a hub account behind an NLB published as an endpoint service;
  spokes consume it with an interface endpoint and point `HTTP(S)_PROXY` at it. "L3 network
  connectivity is NOT required between the central hub and 'spoke' account VPCs, as it leverages AWS
  PrivateLink": the proxy is reached as a service, never as a route, so no packet with a public
  destination crosses a VPC boundary:
  <https://aws.amazon.com/blogs/networking-and-content-delivery/providing-controlled-internet-access-through-centralised-proxy-servers-using-aws-fargate-and-privatelink/>.
  The single-VPC ancestor of the same idea, with the allow-list in Secrets Manager:
  <https://aws.amazon.com/blogs/security/how-to-set-up-an-outbound-vpc-proxy-with-domain-whitelisting-and-content-filtering/>.

- AWS Network Firewall Proxy — the managed version of the above, not available in `us-west-2` (read
  2026-08-23). An explicit forward proxy as a Network Firewall deployment mode
  ("no-source-preservation"), where "clients must be explicitly configured to send traffic to the
  proxy through a PrivateLink endpoint", with AWS's managed rule groups behind it:
  <https://docs.aws.amazon.com/network-firewall/latest/developerguide/network-firewall-proxy-developer-guide.html>.
  Availability: "Try out AWS Network Firewall in *no-source-preservation* deployment with *proxy*
  functionality in your test environment today in US East (Ohio) region", free during public preview:
  <https://aws.amazon.com/about-aws/whats-new/2026/08/aws-network-firewall-forward-proxy-preview/>.
  A revision trigger: the day it reaches `us-west-2` and GA, a hand-run Squid fleet stops being the
  only way to have an explicit proxy.

- VPC peering: <https://docs.aws.amazon.com/vpc/latest/peering/what-is-vpc-peering.html>.

- VPC peering limitations — the page Lesson 44 and D38 quote (read 2026-09-05 for Stage 6c). Its
  *"Edge to edge routing through a gateway or private connection"* section states that a peer cannot
  borrow the other VPC's internet gateway, *"a NAT device"*, a VPN or Direct Connect connection, or
  *"a gateway endpoint that provides connectivity to Amazon S3"*, and that *"VPC peering does not
  support transitive peering relationships"*. *"You cannot connect to or query the Amazon DNS server
  in a peer VPC"* decides INT-22: a private zone reaches a spoke only by being associated with that
  spoke's own VPC, and a missing association fails as NXDOMAIN rather than as a referral. The
  same-Region peering MTU is 9001, and *"unicast reverse path forwarding … is not supported"*:
  <https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html>.

- Elastic IP address transfer between accounts — Stage 6c step 4.5 (read 2026-09-05). *"There is no
  charge for transferring Elastic IP addresses"*; same Region only; a two-step handshake with seven
  days to accept, after which ownership returns to the source; an accepted transfer stays visible to
  the source for 14 days; *"AWS does not notify transfer accounts about pending … requests"*, so the
  two calls are one sitting; and *"any tags that are associated with an Elastic IP address being
  transferred are reset when the transfer is complete"*. The three refusals `./aws/eip-transfer.py`
  checks are raised at accept time, in the recipient account: `InvalidTransfer.AddressAssociated` (the
  source must disassociate first), `InvalidTransfer.AddressCustomPtrSet` (a reverse-DNS record must be
  removed) and `AddressLimitExceeded` (five Elastic IPs per Region by default). BYOIP, IPAM-pool and
  CoIP addresses cannot be transferred:
  <https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/transfer-EIPs-intro-ec2.html>. Re-read
  2026-12-04: the three accept-time refusals, the seven days and the absent notice unchanged (`SUP-063`).

- Gateway endpoints and route priority (read 2026-12-04, for `SUP-074`): a gateway endpoint's route takes
  precedence over a `0.0.0.0/0` route to an internet gateway because the service's range is more
  specific, and a gateway endpoint carries no additional charge:
  <https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html>. The most specific matching
  route decides, a prefix-list route included:
  <https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html>.

- VPC peering unsupported configurations (no edge-to-edge routing — a VPN attached to one VPC cannot reach the peer VPC without NAT): <https://docs.aws.amazon.com/vpc/latest/peering/invalid-peering-configurations.html>.

- Elastic Load Balancing pricing (an ALB bills hourly while it exists — it cannot be "stopped"): <https://aws.amazon.com/elasticloadbalancing/pricing/>.

- AWS Certificate Manager: <https://docs.aws.amazon.com/acm/latest/userguide/acm-overview.html>.

- AWS Private CA (the expensive alternative rejected in D15): <https://docs.aws.amazon.com/privateca/latest/userguide/PcaWelcome.html>.

- ACM: importing certificates (how the internal CA's leaves reach an ALB — free, but never auto-renewed): <https://docs.aws.amazon.com/acm/latest/userguide/import-certificate.html>.

- ACM: certificate transparency logging (why a public certificate would publish the internal hostnames — D15 phase 1): <https://docs.aws.amazon.com/acm/latest/userguide/acm-concepts.html#concept-transparency>.

- Route 53 private hosted zones (the only zones this project owns before Stage 13): <https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zones-private.html>.

- Route 53: associating a VPC and a private hosted zone across accounts — the two-call handshake of Stage 3 step 4.4, and the sentence that answered verification (vii): deleting the authorization is *recommended*, "does not affect the association", and a re-association needs a fresh one: <https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zone-private-associate-vpcs-different-accounts.html>.

- Walkthrough: configure AWS Control Tower without a VPC — the supported cleanup of an existing account's Account Factory VPC is removing its stack instance from `AWSControlTowerBP-VPC-ACCOUNT-FACTORY-V1`, and the Account Factory fields that stop future vends creating one are internet-accessible subnet off, private subnets 0, every Region checkbox cleared (Stage 3 step 0): <https://docs.aws.amazon.com/controltower/latest/userguide/configure-without-vpc.html>.

- Amazon ECR interface VPC endpoints — the minimum S3 gateway-endpoint permission for image pulls is `s3:GetObject` on `arn:aws:s3:::prod-<region>-starport-layer-bucket/*` (Stage 3 step 9.3's fourth family). `ecr.dkr` is the Docker Registry API — *"Docker client commands such as `push` and `pull` use this endpoint"* — while S3 is what a container reaches to download layers, so a push never touches the S3 gateway endpoint and the allow-list's missing `PutObject` on the starport bucket is the documented shape (Stage 6 step 5.0, `buildbox.md` §P): <https://docs.aws.amazon.com/AmazonECR/latest/userguide/vpc-endpoints.html>.

- SSM Agent communications with AWS managed S3 buckets — the bucket list behind Stage 3 step 9.3's SSM family: `amazon-ssm-<region>` (agent updates) and `aws-ssm-<region>` (SSM document modules) at minimum, plus the patching and Distributor buckets this design does not use: <https://docs.aws.amazon.com/systems-manager/latest/userguide/ssm-agent-technical-details.html>.

- Update dnf on an Amazon Linux instance without internet access — AL2023's default `mirrorlist=` URL points into the regional repository bucket itself (`al2023-repos-<region>-de612dc2`, the S3 dualstack hostname), so the S3 gateway endpoint carries the whole package path; only a repo file referencing `cdn.amazonlinux.com` needs internet (Stage 3): <https://repost.aws/knowledge-center/ec2-al1-al2-update-yum-without-internet>.

- Amazon Linux 2023's Squid, read 2026-11-21 for the proxy host's replacement (Stage 12 step 2.2): the
  AL2023.12 package list as of 2023.12.20261021 has `squid` `6.13-1.amzn2023.0.6`, full support to
  2029-06-30; release 2023.12.20261112's core updated packages list `squid-6.13-1.amzn2023.0.7`; the
  2023.12.20261120 release, the new image's, lists none:
  <https://docs.aws.amazon.com/linux/al2023/release-notes/all-packages-AL2023.12.html>,
  <https://docs.aws.amazon.com/linux/al2023/release-notes/relnotes-2023.12.html>,
  <https://docs.aws.amazon.com/linux/al2023/release-notes/relnotes-2023.12.20261112.html>,
  <https://docs.aws.amazon.com/linux/al2023/release-notes/relnotes-2023.12.20261120.html>.

- Amazon Linux 2023's memory floor, zram and update-motd, read 2026-11-22 for the hub hosts' sizes
  (`SUP-405`, `SUP-406`): the system-requirements page gives 512 MB as the minimum, says a `dnf upgrade`
  between some releases can need more, and turns zram swap on by default since AL2023.3 for instance types
  under 800 MB, naming the nano sizes; the page on package updates names no update-motd; issue 441 on
  AWS's AL2023 tracker (opened 2023-09-09, open) has `update-motd.service` refresh the message at a reboot
  or once a day:
  <https://docs.aws.amazon.com/linux/al2023/ug/system-requirements.html>,
  <https://docs.aws.amazon.com/linux/al2023/ug/managing-repos-os-updates.html>,
  <https://github.com/amazonlinux/amazon-linux-2023/issues/441>.

- ICANN resolution 2024.07.29.06, reserving `.internal` from delegation in the root zone for private use — why D36 fixes the internal naming on that suffix: <https://www.icann.org/en/board-activities-and-meetings/materials/approved-resolutions-special-meeting-of-the-icann-board-29-07-2024-en>.

- VPC endpoint private DNS (served by an AWS-managed zone, scoped to the endpoint's own VPC — the limit behind Stage 3 step 4's second note): <https://docs.aws.amazon.com/vpc/latest/privatelink/privatelink-access-aws-services.html>.

- MWAA: VPC endpoints for a private-routing environment, and the Route 53 private-zone technique for names an endpoint's own private DNS will not answer (Stage 10 step 4): <https://docs.aws.amazon.com/mwaa/latest/userguide/vpc-vpe-create-access.html>.

- MWAA: managing access to service-specific VPC endpoints: <https://docs.aws.amazon.com/mwaa/latest/userguide/vpc-vpe-access.html>.

- SageMaker Unified Studio: accessing the portal — the domain URL is issued by AWS and handed to users, so nothing here needs a domain of ours (D15 phase 1): <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/getting-started-access-the-portal.html>.

- Chrome's Local Network Access permission — a public page's request to a private address is gated
  behind a user grant, and ungranted it rejects as `TypeError: Failed to fetch`. A non-AWS term in the
  reach question (Lesson 43): on the full-tunnel laptop the SMUS portal is a public origin while
  `glue`, `sagemaker.api` and the `*.studio.<region>.sagemaker.aws` subtree resolve to the VPC's
  interface endpoints, so the portal needs the grant to work on the VPN at all:
  <https://developer.chrome.com/blog/local-network-access>. Its predecessor, Private Network Access,
  carries the address-space model the gate is built on:
  <https://developer.chrome.com/blog/private-network-access-update>.

- Chromium's proxy flags — `--proxy-server` and `--proxy-bypass-list`, the bypass-rule syntax (suffix
  patterns, IP literals, `<local>`); with neither flag Chrome reads the platform's system proxy, which
  on macOS is empty while the WireGuard tunnel is primary (issue #67), so the flag is the working path
  (`runbooks/client-vpn-proxy-configuration.md` §4.1):
  <https://www.chromium.org/developers/design-documents/network-settings/>.

- Squid's `acl` directive — for a request naming an IP address, `dstdomain` matches the name a reverse
  lookup of that address returns, unless the `-n` option is set (read 2026-10-17). The pages for Squid
  6.9 and 5.10, read 2026-11-21, give `acl aclname dstdomain [-n] .foo.com ...`, the flag before the
  names, which `render-squid.sh.tftpl` writes on the allow-list planes for `threat-model.md`'s `TM-01`:
  <https://www.squid-cache.org/Doc/config/acl/>,
  <https://www.squid-cache.org/Versions/v6/cfgman/acl.html>,
  <https://www.squid-cache.org/Versions/v5/cfgman/acl.html>.

- Amazon EC2 user data — *"User data is limited to 16 KB, in raw form, before it is base64-encoded"*
  (read 2026-11-21); the proxy host's rendered user data is 15,148 bytes with `TM-01`'s `-n`
  (`log-stage-11-dlp.md`, 2026-11-21):
  <https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/user-data.html>.

- Amazon Linux 2023 release notes — the 2023.12.20260917 release, the proxy host's image, names no Squid
  update, and the AL2023.12 package list describes 2023.12.20261021 (read 2026-11-21, the Squid row not
  reached), so the host's Squid version is unread:
  <https://docs.aws.amazon.com/linux/al2023/release-notes/relnotes-2023.12.20260917.md>,
  <https://docs.aws.amazon.com/linux/al2023/release-notes/all-packages-AL2023.12.html>.

- Amazon EC2 instance hostname types — *"compute.amazonaws.com is the domain provided by AWS for
  IPv4-based public hostnames"* (the example `ec2-52-54-55-66.ap-southeast-2.compute.amazonaws.com`), and
  such a name resolves to the private address inside its VPC and to the public one from anywhere else, so
  the compute plane's `.amazonaws.com` entry names hosts any AWS account controls and a lookup from the
  hub returns an address `to_private` does not catch (read 2026-10-17, `threat-model.md`'s `TM-03`):
  <https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/hostname-types.html>. The VPC side of the same
  split-horizon rule: <https://docs.aws.amazon.com/vpc/latest/userguide/AmazonDNS-concepts.html>.

- Amazon API Gateway: invoking a REST API — the default endpoint is
  `https://<api-id>.execute-api.<region>.amazonaws.com/<stage>/`, callable without a signature when the
  API's owner allows it (read 2026-10-17, `TM-03`):
  <https://docs.aws.amazon.com/apigateway/latest/developerguide/how-to-call-api.html>.

## SageMaker and shared storage

- SageMaker Studio notebooks and internet access: <https://docs.aws.amazon.com/sagemaker/latest/dg/studio-notebooks-and-internet-access.html>.
  Without a NAT, the page asks for interface endpoints to the SageMaker API and runtime; read 2026-12-01
  through a search summary, against Sandbox's runtime endpoint carrying no connection while spaces ran
  (`docs/SMUS.md`, *`VpcOnly` — where the traffic runs*).

- SageMaker Studio custom images: <https://docs.aws.amazon.com/sagemaker/latest/dg/studio-byoi.html>.

- Connect to SageMaker Studio through an interface VPC endpoint (`aws.sagemaker.<region>.studio`, plus the note that `CreatePresignedDomainUrl` travels through the *SageMaker API* endpoint, and that users outside the VPC can still reach the Studio UI over the internet unless an IAM condition stops them): <https://docs.aws.amazon.com/sagemaker/latest/dg/studio-interface-endpoint.html>.

- SageMaker IAM condition keys (`sagemaker:VpcSubnets`, `NetworkIsolation`, `InstanceTypes`, `VolumeKmsKey`): <https://docs.aws.amazon.com/sagemaker/latest/dg/security_iam_service-with-iam.html>.

- SageMaker `RetentionPolicy` for `DeleteDomain` (defaults to `Retain`): <https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_RetentionPolicy.html>.

- SageMaker `DescribeApp` and ListApps's `AppDetails`, read 2026-11-21 for `SUP-229`: DescribeApp's
  `CreationTime` says an application restarted within 24 hours of its last shutdown is an update that keeps
  its metadata; `AppDetails` gives only the creation time:
  <https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_DescribeApp.html>,
  <https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_AppDetails.html>.

- SageMaker Pipelines (a D7 option): <https://docs.aws.amazon.com/sagemaker/latest/dg/pipelines.html>.

- SageMaker Model Registry (model promotion, Stage 10): <https://docs.aws.amazon.com/sagemaker/latest/dg/model-registry.html>.

- Amazon SageMaker Unified Studio (the direction a large institution would evaluate first, §11): <https://aws.amazon.com/sagemaker/unified-studio/>.

- Create a SageMaker Unified Studio domain, manual setup — names the two roles the domain asks for, `AmazonSageMakerDomainExecution` and `AmazonSageMakerDomainService`, and shows the domain being created through the **DataZone** console (Stage 1c step 7.6: which namespace the domain evaluates under): <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/create-domain-sagemaker-unified-studio-manual.html>.

- SageMaker Unified Studio terminology and concepts — the definitions `docs/SMUS.md`'s object-model section quotes (domain, domain unit, project and its three capabilities, project profile, the project S3 path and its `<bucket>/<domain_id>/<project_id>/<scope>/` structure, S3 Object Collection): <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/concepts.html>. Read 2026-08-19.

- Project profiles in SageMaker Unified Studio — the template definition and the four template profiles: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/project-profiles.html>. Read 2026-08-19.

- Custom project profile — the console fields a profile fixes (blueprint set, pinned account/Region or account pools, Tooling deployment settings, S3-or-Git files storage, authorization, readiness) and the "Projects do not provide strong security isolation" sentence `docs/SMUS.md` quotes: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/custom.html>. Read 2026-08-19.

- Enable Tooling blueprint (SMUS admin guide) — the console flow's **Authorized domain units** field is the half `PutEnvironmentBlueprintConfiguration` does not perform: the API creates the configuration, the console also authorizes it, which is why step 1.4's API-enabled blueprints authorized nobody (the `Caller is not authorized to create environment using blueprintId` rollback): <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/enable-tooling-blueprint.html>. Read 2026-08-22.

- Enable or disable blueprints (SMUS admin guide) — the console path to a blueprint's **Enable**: **View domains**, the domain, the **Blueprints** tab, a radio, **Enable** or **Disable**. It names none of the enable form's fields, which Stage 17 step 1.2 read in the console on 2026-10-18: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/enable-disable-blueprints.html>. Read 2026-10-18.

- Manage blueprint authorization, and the domain-unit policy list (SMUS admin guide) — a blueprint's **Authorization** tab (add/remove domain units, the cascade toggle) and the authorization policies a domain unit carries; the DataZone user guide names the blueprint configuration's two grantable policies: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/authorization-for-blueprints.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/domain-units.html>, <https://docs.aws.amazon.com/datazone/latest/userguide/assign-authorization-policies-in-blueprint-config.html>. Read 2026-08-22.

- `AddPolicyGrant` (DataZone API reference) — `CREATE_ENVIRONMENT_FROM_BLUEPRINT` on entity `ENVIRONMENT_BLUEPRINT_CONFIGURATION`, whose `entityIdentifier` format the reference does not give (every derivable spelling is rejected as *format invalid*): <https://docs.aws.amazon.com/datazone/latest/APIReference/API_AddPolicyGrant.html>; the open re:Post asking the same question: <https://repost.aws/questions/QUjdtJm8DRTFG_qx0vbVNh1g/amazon-data-zone-add-policy-grant-list-policy-grants-rejects-environment-blueprint-configuration-identifier-what-is-the-correct-format>. Read 2026-08-22.

- `aws-samples/sample-automate-sagemaker-unified-studio-using-iac` — the working CloudFormation that settles both undocumented halves of the blueprint grant: `EntityIdentifier: "${AWS::AccountId}:${EnvironmentBlueprintId}"` (the configuration-owning account) and the principal (every project in a domain unit, designation `CONTRIBUTOR`). `terraform-modules/sagemaker-prereqs/grants.tf` copies it: <https://github.com/aws-samples/sample-automate-sagemaker-unified-studio-using-iac>. Read 2026-08-22.

- S3-based shared project storage for SMUS projects (2025-09 announcement) — the `amazon-datazone-<account-id>-<region>-<domain-id>` bucket pattern, the `shared/` mount in JupyterLab/Code Editor, S3 as the post-CodeCommit default: <https://aws.amazon.com/blogs/big-data/amazon-sagemaker-introduces-amazon-s3-based-shared-storage-for-enhanced-project-collaboration/>. Read 2026-08-19.

- Amazon S3 data in SageMaker Unified Studio — the S3 Object Collection asset type for existing buckets/prefixes: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/data-s3.html>. Read 2026-08-19.

- Connect to Amazon S3 from SageMaker Unified Studio — the S3 connection Stage 16 wires. The console
  path is **Connections → Create connection → Amazon S3** (the user observed the same act offered as
  *Add S3 location*; whether they are one form is the stage's 4.2 reading). Fields: Name (required),
  S3 URI (optional; with none, every bucket the credential can see is listed), Region, and an optional
  access role picked from a dropdown of existing roles, required cross-account. The post-create
  verification is an S3 Access Grants location registered for the URI against that role; a failed
  registration means delete the connection and recreate, there is no repair path:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/connecting-amazon-s3.html>.
  Read 2026-08-26.

- Adding existing Amazon S3 data to a SageMaker Unified Studio project — the two prerequisites Stage
  16 chooses between. Option 1 (recommended by AWS): a dedicated access role with the documented trust
  (`access-grants.s3.amazonaws.com` with `aws:SourceAccount` + `sts:SetSourceIdentity`, and the project
  role with `sts:ExternalId` = the project id and tag-session conditions) and inline S3 +
  Access-Grants-management + `iam:PassRole` statements. Option 2: the S3 and Access-Grants-management
  statements inline on the project role (no `iam:PassRole`, there being no access role to pass). A
  bucket policy is prescribed only cross-account, and SMUS uses an existing S3 Access Grants instance
  or creates one itself — matching the measured SMUS-born Sandbox instance:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/adding-existing-s3-data.html>.
  Read 2026-08-26.

- The DataZone connection API triple behind the form (Stage 16 verification (iv)'s vocabulary): `CreateConnection` carries the access role as top-level `awsLocation.accessRole` (and an `enableTrustedIdentityPropagation` flag), `S3PropertiesInput` is only `s3Uri` + `registerS3AccessGrantLocation` + `s3AccessGrantLocationId` (no role field), and `GetConnection` returns `connectionCredentials` — an STS triple, so connections vend credentials: <https://docs.aws.amazon.com/datazone/latest/APIReference/API_CreateConnection.html>, <https://docs.aws.amazon.com/datazone/latest/APIReference/API_S3PropertiesInput.html>, <https://docs.aws.amazon.com/datazone/latest/APIReference/API_GetConnection.html>. Read 2026-08-26.

- Publishing and subscribing S3 data in SageMaker Unified Studio — catalog-subscribed S3 assets are fulfilled through S3 Access Grants (read-only or read/write chosen at approval), and revocation leaves up to ~20 minutes of residual access (≤5 min to still obtain credentials + a 15-min credential lifetime) — the bearer residual Stage 16 verification (viii) measures on its own grants: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/data-s3-publish.html>. Read 2026-08-26.

- Sharing and data products in SageMaker Unified Studio (read 2026-09-13). *Share* gives S3, Glue (SageMaker Lakehouse) and QuickSight assets to other projects or to users and groups; for S3 it makes the data *"available to the projects you specify right away, without needing a subscription process"*, and the asset then shows under approved subscription requests, revocable: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/share-assets.html>. A data product groups assets into *"well-defined, self-contained packages"* for a business use case, published and subscribed as one unit, and is created from *Manage → Catalog management → Assets* by choosing assets: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/data-products.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/create-new-data-product.html>. The concepts page scopes the SageMaker Catalog to the domain, with discovery crossing the account and Region boundary; it names no sharing across domains.

- Amazon DataZone data lineage, read 2026-09-18 for Stage 6f step 6.2. It is
  **OpenLineage-compatible**, and arrives three ways: automatically *"from AWS Glue and Amazon
  Redshift databases when added to Amazon DataZone"*; from *"Spark ETL job runs in AWS Glue (v5.0 and
  higher) console or notebooks"* configured to send events; and through the OpenLineage-compatible
  APIs for *"transformations in Amazon S3, AWS Glue, and other services"*. **The automatic half is
  configured with the blueprints** on the page's account: *"domain administrators can configure lineage
  while setting up data lake and data warehouse built-in blueprints which ensures that all data source
  runs created from those resources are enabled for automatic lineage capture"*, a console option on
  the blueprint's Region (*Import data lineage*). On this domain the setting is the connection's
  `glueLineageSyncEnabled` (read 2026-10-18), not a field of the blueprint configuration. The page
  also says `GetLineageNode` and `ListLineageNodeHistory` are open to every domain user and that
  `PostLineageEvent` is authorized by IAM at the API Gateway layer. Two node types, **dataset** (auto-generated with a Glue or Redshift icon for published
  assets, created by hand for anything else) and **job (run)**, keyed by a `sourceIdentifier` whose
  shape is given per type. The page names no orchestrator, so whether MWAA Serverless emits anything
  is unanswered and is [Stage 10](plan/stages/stage-10-orchestration-promotion.md) step 3.3:
  <https://docs.aws.amazon.com/datazone/latest/userguide/datazone-data-lineage.html>.
- Automate lineage capture from tools, SageMaker Unified Studio, read 2026-10-19 for Stage 18 step 7.1:
  the Spark settings a Glue job carries to post lineage, `spark.extraListeners` naming
  `io.openlineage.spark.agent.OpenLineageSparkListener`, `spark.openlineage.transport.type=amazon_datazone_api`,
  the domain, the account, the job name and two facet settings, with OpenLineage built into Glue 5.0 and
  later for Spark DataFrames only:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/datazone-data-lineage-automate-capture-from-tools.html>.
- Troubleshooting data lineage, SageMaker Unified Studio, read 2026-10-19 for Stage 18 step 7.1: *"If the
  AWS Glue ETL is in VPC, make sure the Amazon DataZone VPC endpoint is deployed in that VPC"*; a graph
  shows only when a node is an asset; a job reading S3 paths yields S3 dataset nodes; the driver logs
  *"Successfully posted a LineageEvent"*:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/datazone-lineage-troubleshooting.html>.
- The lineage section of the SageMaker Unified Studio user guide, read 2026-11-16 for
  [Stage 20](plan/stages/stage-20-dbt-lineage.md), whose first question lists the capture mechanisms from
  these pages. The overview, *"an OpenLineage-compatible feature"* fed by OpenLineage-enabled systems, by
  the APIs and by data connections:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/datazone-data-lineage.html>.
  - The support matrix, in two tables. Tools: a JupyterLab notebook on a Glue or an EMR Serverless Spark
    session *"Automated"* (*"Spark DataFrames only; remote workflow execution"*), Visual ETL *"Automated"*
    in Glue's compatibility mode and *"Not supported"* in fine-grained mode, the query editor on Amazon
    Redshift *"Automated"*. Services: a Glue crawler and Amazon Redshift *"Automated by default in
    SageMaker Unified Studio"* (*"Redshift System tables will be used to retrieve user queries and lineage
    is generated by parsing those queries"*), *"AWS Glue jobs in AWS Glue console"* and EMR *"Not automated
    by default"* (EMR Serverless 7.5+, EMR on EC2 7.11+, EMR on EKS 7.12+). No row for Athena, dbt, Airflow
    or MWAA:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/datazone-support-matrix.html>.
  - Data lineage support: *"capture and store lineage events beyond what is available in Amazon SageMaker
    Unified Studio"*; *"The custom transport was merged into OpenLineage version 1.33.0"*:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/datazone-data-lineage-support.html>.
  - What is OpenLineage?: *"Currently, Amazon SageMaker Unified Studio only supports RunEvents."*;
    *"OpenLineage 1.22.0+ versions are supported."*:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/datazone-data-lineage-what-is-openlineage.html>.
  - Automate lineage capture from data connections, for Glue (Lakehouse) and Amazon Redshift connections
    alone: *"For every connection created, lineage is not automatically enabled."*; the switch is *Import
    data lineage* under the data source's connection details; *"Lineage is captured only for crawlers which
    imported less than 250 tables in a crawler run."*; a Redshift run is daily, from the system tables,
    with a first pull about 5 minutes after enabling and *"You can configure specific time
    programmatically"*, no API named:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/datazone-data-lineage-automate-capture-from-data-connections.html>.
  - Automate lineage capture from tools, read again: *"LineageEvent has a size limit of 300KB."*; a
    notebook session names its job in a `%%configure` cell; *"for AWS Glue Spark executions in notebooks,
    lineage capture is automated when scheduled with workflow in shared environment using remote
    workflows"* (the URL two rows above).
  - The `sourceIdentifier` of a node: a job is `<namespace>.<name>`, a job run
    `<job's namespace>.<job's name>/<run_id>`; a dataset becomes a Glue table's ARN through its symlink when
    the event's `environment-properties` carries `GLUE_VERSION` and its like; a namespace beginning
    `redshift` becomes a Redshift ARN, `redshift-serverless` in it giving
    `arn:aws:redshift-serverless:<region>:<account>:table/<workgroup>/<database>/<schema>/<table>`; the
    page's example for a serverless workgroup has the namespace
    `redshift://<workgroup>.<account>.<region>.redshift-serverless.amazonaws.com:5439` and the name
    `<database>.<schema>.<table>`, and the convention it quotes for the namespace is
    `provider://{cluster_identifier or workgroup}.{region_name}:{port}`; *"In all other cases, dataset
    nodes' sourceIdentifier is populated using <namespace>/<name>"*; no word on Athena, Trino, Iceberg,
    dbt or letter case:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/datazone-data-lineage-sourceIdentifier-attribute.html>.
  - Linking dataset nodes with assets: the link is made *"based on the sourceIdentifier value"*, which an
    asset carries as `AssetCommonDetailsForm::sourceIdentifier`:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/datazone-data-lineage-linking-nodes.html>.
  - Permissions and authorization: `GetLineageNode`, `ListLineageNodeHistory` and `QueryGraph` come with
    `AmazonSageMakerDomainExecution`, so every user of a domain reads the graph; `ListLineageEvents` and
    `GetLineageEvent` need their own allow; posting needs `datazone:PostLineageEvent`, authorized *"at API
    Gateway layer"*; the Redshift capture asks the connection's credentials for the `sys:operator` role and
    `SELECT` on the tables:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/datazone-data-lineage-permissions.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/datazone-data-lineage-authorization.html>.
  - Publishing lineage programmatically, the operations `PostLineageEvent`, `GetLineageEvent`,
    `ListLineageEvents`, `DeleteLineageEvent`, `QueryGraph`, `GetLineageNode` and `ListLineageNodeHistory`:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/datazone-data-lineage-apis.html>.
  - The authorization and API pages read again 2026-11-21, for Stage 20's 3.4 and xv: neither names who may
    call `DeleteLineageEvent` or what it removes (`SUP-401`), nor a check of a posted event against the
    dataset's owning project (`SUP-402`).
  - The graph in the portal: dataset, job and job-run nodes, column lineage *"when available in dataset
    nodes"*, a node's versions; in IAM mode a server-side *Query Graph mode* of 1 to 5 hops and a
    client-side *Event Timestamp mode*; a sample graph under *Try sample data lineage*:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/datazone-visualizing-data-lineage-idc-mode.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/datazone-visualizing-data-lineage-iam-mode.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/datazone-data-lineage-sample-experience.html>.
  - Troubleshooting, read again in its Markdown form. For an event published programmatically: *"Lineage
    graphs are only visible in Amazon SageMaker Unified Studio if at least one node of the graph is an
    asset."* and *"If not matching, fix the namespace and name of the dataset in the lineage event and
    publish the lineage event again."* Under Glue's own jobs, the page's one mention of the symlink:
    *"Check if your dataset node has glue arn prefix in the namespace of the node or in the "symlink" facet
    of the node."* No word on Athena or dbt. The Redshift capture leaves out external tables, `COPY` and
    `UNLOAD`, `MERGE` and `UPDATE`, events over 16 MB and datashares, and its runs are read with
    `list-job-runs` and `get-job-run` on the connection's `lineageJobId` (the URL above).
- The catalog's pages read again 2026-11-16 for Stage 20's runbook of the catalog (its step 1.5). New to
  this file, an asset created by hand: an asset is *"an entity that presents a single physical data object
  (for example, a table, a dashboard, a file) or virtual data object (for example, a view)"*, manual
  publishing *"is a one-time operation"*, and the asset is *"stored in the inventory until you decide to
  publish it"*:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/create-data-asset-manually.html>.
  Read again under the URLs this file already holds: data products, their publication (*"Any unpublished
  data assets that are in this data product will become published, but will only be available through this
  data product."*), subscription, approval and republication; a Glue data source, with *Import data lineage*
  under its connection; a metadata form. The pages on publishing, on subscribing to a managed asset and on
  granting access did not load under the names asked for, and nothing here is quoted from them.
- Amazon DataZone's Glue data source, read 2026-09-18 for Stage 6f step 3.1, and it carries three
  sentences the step needed. **A data source takes any database by name**: *"You can either choose an
  AWS Glue database from the dropdown or type a database name… If you want to bring assets from a
  database that is not created by the environment, then you must type the name of the database
  instead of selecting it from the dropdown"* — the dropdown offers only the environment's publishing
  and subscription databases. **Creating one writes Lake Formation grants**: *"When an AWS Glue data
  source is created, Amazon DataZone creates the Lake Formation 'read only' permissions for the IAM
  role of the environment that is used to create the data source to access **all the tables** in the
  AWS Glue databases used in the data source"*. **And it tags the database**:
  `DataZoneDiscoverable_${domainId}: true` (Lesson 29 — an attribute assigned to describe becomes a
  selector). The same page names the two publish-time switches, *Publishing settings* and *Automated
  business name generation*:
  <https://docs.aws.amazon.com/datazone/latest/userguide/create-glue-data-source.html>. The
  managed-asset page adds that **cross-Region sharing of Glue assets is not supported** (this estate's
  shares are cross-account, same Region) and gives the manage-access role's four permissions as
  `DESCRIBE` + `DESCRIBE GRANTABLE` on the database and `DESCRIBE`, `SELECT`, `DESCRIBE GRANTABLE`,
  `SELECT GRANTABLE` on the table:
  <https://docs.aws.amazon.com/datazone/latest/userguide/grant-access-to-glue-asset.html>.
- Amazon DataZone concepts and managed-asset fulfilment (read 2026-09-13, for Stage 6f). The concepts page: *"An AWS account can be associated with one or more Amazon DataZone domain"*; an approved subscription is fulfilled *"by creating the necessary grants in AWS Lake Formation or Amazon Redshift"*, automatically only for managed assets (Glue tables, Redshift tables and views), with an EventBridge event for the rest; project members are owners, contributors, consumers, stewards and viewers: <https://docs.aws.amazon.com/datazone/latest/userguide/datazone-concepts.html>. The Glue-asset page: *"Access management for the AWS Glue Data Catalog assets using the AWS Lake Formation LF-TBAC method is not supported"*, cross-Region sharing is not supported, the table *"must be Lake Formation-managed"*, and the manage-access role needs `DESCRIBE` and `DESCRIBE GRANTABLE` on the database and `DESCRIBE`, `SELECT` and both grantable on the table: <https://docs.aws.amazon.com/datazone/latest/userguide/grant-access-to-glue-asset.html>. The SageMaker Unified Studio subscription page says a project is subscribed *"when the publisher approves your request"*: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/subscribe-to-data-assets-managed.html>.

- Amazon DataZone and SageMaker Unified Studio, AI recommendations for names and descriptions (read
  2026-10-18, for Stage 6f step 5.1; the page is `autodoc` in both guides). The feature is powered by
  Amazon Bedrock and inherits its controls and automated abuse detection. US West (Oregon) is a
  supported Region, and the pages use Bedrock's cross-Region endpoint for US East (Ohio) alone, plus,
  on the Unified Studio page, for glossary-term generation in every supported Region. Business names
  are switched on per data source (*automated business name generation*) or by the
  `predictionConfiguration` flag of `CreateAsset`; the quotas are 50,000 name and 10,000 description
  generations a month; a custom asset type takes the feature through the relational-table form; and a
  suggestion nobody accepts stays out of a published asset:
  <https://docs.aws.amazon.com/datazone/latest/userguide/autodoc.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/autodoc.html>. The inputs are
  in the launch post (AWS Big Data blog, 2024-04-02): the asset's table names, column names and the
  producer's optional metadata, and no table rows unless the user puts them in the metadata; the model
  is not named and the service manages the choice:
  <https://aws.amazon.com/blogs/big-data/ai-recommendations-for-descriptions-in-amazon-datazone-for-enhanced-business-data-cataloging-and-discovery-is-now-generally-available/>.
  The custom-asset post (2025-07-01) shows a table name, columns and types as the input of a custom
  structured asset:
  <https://aws.amazon.com/blogs/big-data/introducing-genai-powered-business-description-recommendations-for-custom-assets-in-amazon-sagemaker-catalog/>.
  The pricing page prices descriptions by token (USD 0.015 input, 0.075 output per 1,000) and business
  names as compute (USD 1.776 per unit, 0.2 free a month, per completed job):
  <https://aws.amazon.com/datazone/pricing/>. Bedrock's abuse-detection page, read again, lists Claude
  Fable 5 and 5.1 and most OpenAI models as the retention exceptions, and puts retained inputs of a
  cross-Region request in the destination Regions:
  <https://docs.aws.amazon.com/bedrock/latest/userguide/abuse-detection.html>.
- Amazon DataZone authorization for the catalog calls (read 2026-10-18, for Stage 6f decision 5). Each
  authenticated context maps to a user profile, IAM roles included, and the project designation (owner,
  contributor, viewer) decides the action:
  <https://docs.aws.amazon.com/datazone/latest/userguide/security-authorization.html>,
  <https://docs.aws.amazon.com/datazone/latest/userguide/user-management-portal.html>. Publishing needs
  the owner or contributor designation, and the publisher may switch subscription approval off for an
  asset: <https://docs.aws.amazon.com/datazone/latest/userguide/publishing-data-asset.html>. A request
  needs membership of a project:
  <https://docs.aws.amazon.com/datazone/latest/userguide/subscribe-to-data-assets-managed-by-datazone.html>.
  Approving, rejecting and revoking need membership of the owning project, and a request is approved at
  creation when the requester is an owner or contributor of both the owning and the requesting project:
  <https://docs.aws.amazon.com/datazone/latest/userguide/approve-reject-subscription-request.html>,
  <https://docs.aws.amazon.com/datazone/latest/userguide/revoke-subscription.html>. The connection
  property behind the Glue lineage sync, which the API reference describes as lineage sync for tables
  managed by Glue crawlers:
  <https://docs.aws.amazon.com/datazone/latest/APIReference/API_LakehousePropertiesOutput.html>.
- Approving a subscription with row and column filters in SageMaker Unified Studio (read 2026-10-27, for
  Stage 6f decision 2 and Stage 11 decision 12). For a Glue table the filters applied to a subscription
  are unioned into one Lake Formation data cells filter, and the subscriber project gets read-only
  `SELECT` through it; for Redshift, a late-binding view:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/grant-access-with-filters.html>.
- SageMaker Unified Studio workflows and the MWAA Serverless operators (read 2026-10-28, for
  [Stage 19](plan/stages/stage-19-smus-native-data-product.md) question 1): the editor's "over 80 tasks"
  and its General Purpose group:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/serverless-visual-workflows.html>;
  the supported operators by family, the Catalog family holding `GlueCatalogCreateDatabaseOperator`,
  `GlueCatalogCreateTableOperator`, `GlueCatalogDeleteTableOperator`, the partition sensor and the crawler
  operators, and no DataZone operator:
  <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/operators.html>; the nineteen
  operators announced 2026-07-08:
  <https://aws.amazon.com/about-aws/whats-new/2026/07/apache-airflow-operators-amazon-sagemaker-unified-studio-workflows/>;
  the provider's `GlueCatalogCreateTableOperator` (`database_name`, `table_name`, `table_input`,
  `catalog_id`, `if_exists`), whose `execute` passes `DatabaseName`, `TableInput` and `CatalogId` alone:
  <https://airflow.apache.org/docs/apache-airflow-providers-amazon/stable/_api/airflow/providers/amazon/aws/operators/glue_catalog/index.html>,
  <https://airflow.apache.org/docs/apache-airflow-providers-amazon/stable/_modules/airflow/providers/amazon/aws/operators/glue_catalog.html>;
  Glue's `CreateTable` taking `OpenTableFormatInput` beside `TableInput`:
  <https://docs.aws.amazon.com/glue/latest/webapi/API_CreateTable.html>.
- Publishing, data products and subscriptions in SageMaker Unified Studio (read 2026-10-28, for Stage 19
  questions 1 and 2). The data source's publishing setting and schedule, created by API with
  `publishOnImport`: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/create-data-source.html>;
  publishing from the inventory by an owner or a contributor, the latest revision alone:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/update-metadata.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/data-publishing.html>; data
  products, "a single request", publishing one publishes its assets through it alone, republishing moves
  the subscribers' access, the owning project grants:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/data-products.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/create-new-data-product.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/publish-data-product.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/subscribe-data-product.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/review-grant-subscription-to-data-product.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/republish-data-product.html>;
  approval by a member of the owning project, auto-approval when the requester is one, full or filtered
  access: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/approve-reject-subscription-request.html>;
  managed and unmanaged assets:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/grant-access-to-unmanaged-asset.html>;
  a Glue asset's fulfilment, the publisher's grants, no LF-TBAC, the subscribed table queried from
  Athena, Redshift or Spark:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/grant-access-to-glue-asset.html>;
  a Redshift asset's fulfilment, grants in one database, a datashare and a view across workgroups, the
  authorization across accounts, no cross-Region:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/grant-access-to-redshift-asset.html>;
  no subscription to a resource link:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/troubleshooting-issues.html>;
  the DataZone APIs and the subscription target in a custom environment, Glue or Redshift:
  <https://docs.aws.amazon.com/datazone/latest/APIReference/API_CreateDataProduct.html>,
  <https://docs.aws.amazon.com/datazone/latest/APIReference/API_CreateListingChangeSet.html>,
  <https://docs.aws.amazon.com/datazone/latest/APIReference/API_StartDataSourceRun.html>,
  <https://docs.aws.amazon.com/datazone/latest/APIReference/API_CreateDataSource.html>,
  <https://docs.aws.amazon.com/datazone/latest/APIReference/API_CreateSubscriptionRequest.html>,
  <https://docs.aws.amazon.com/datazone/latest/APIReference/API_CreateSubscriptionTarget.html>,
  <https://docs.aws.amazon.com/datazone/latest/userguide/configure-subscription-target-in-custom-environment.html>,
  <https://docs.aws.amazon.com/datazone/latest/userguide/datazone-concepts.html>,
  <https://docs.aws.amazon.com/datazone/latest/userguide/working-with-blueprints.html>.
- `CreateDataProduct`'s prerequisites (re-read 2026-11-16, for Stage 19 decision 26 and `SUP-369`): a data
  product's name unique within the domain, no existing data product of the same name; the reference's
  duplicate example answers `ConflictException`, *"Conflict with dataProduct <id>"*:
  <https://docs.aws.amazon.com/datazone/latest/APIReference/API_CreateDataProduct.html>,
  <https://docs.aws.amazon.com/boto3/latest/reference/services/datazone/client/create_data_product.html>.
- Metadata forms in SageMaker Unified Studio (read 2026-11-08, for Stage 19 decision 4 and 1.3): a form
  created from *Manage → Catalog management → Metadata forms*, enabled by default, its field types
  `String`, `Integer`, `Long`, `Float`, `Double`, `Boolean`, `Date` and `Business glossary`, none
  enumerated, each field optionally `Required`; a form made required on publishing by a domain unit's
  metadata rule, the portal adding or prompting for it:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/standardize-metadata-forms.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/metadata-rules-publishing.html>;
  the catalog's items moved under *Manage* on 2026-09-17, 2026-10-08 and 2026-10-20:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/release-notes.html>.
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/create-metadata-form.html>
  answered an empty page that day.
- Where a data product's metadata lives (read 2026-11-23, for `catalog.py` `CT-18` and Stage 19 decision 4
  after `SUP-482`): a metadata rule applies to *"data products, data assets, or both"*, and its scope says
  which of the two the required forms attach to; a product manages metadata and access *"at the data product
  level"*, *"rather than individually"*; an unpublished asset is published by its product's publication and
  available through the product alone. No page states whether an item takes the product's forms, which forms
  an approver sees, or where a classification belongs:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/metadata-rules-publishing.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/data-products.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/publish-data-product.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/subscribe-data-product.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/review-grant-subscription-to-data-product.html>,
  <https://docs.aws.amazon.com/datazone/latest/userguide/metadata-rules-publishing.html>.
- A metadata form's owning project (read 2026-11-10, for Stage 19 decision 4's owner question):
  `CreateFormType` requires `owningProjectIdentifier`, *"the project that owns this metadata form type"*:
  <https://docs.aws.amazon.com/datazone/latest/APIReference/API_CreateFormType.html>; only a member of
  the owning project creates, edits or deletes a form:
  <https://docs.aws.amazon.com/datazone/latest/userguide/create-metadata-form.html>; the *Metadata forms*
  page lists every form in the domain, a form's display name and description change after creation and
  its technical name does not, and a form is disabled and detached from every asset before it is deleted:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/standardize-metadata-forms.html>;
  `DeleteFormType` requires the form type in use by no asset type and no asset:
  <https://docs.aws.amazon.com/datazone/latest/APIReference/API_DeleteFormType.html>. None of these pages,
  `update-metadata.html` included, says whether a project other than the owner may attach a form, and the
  CLI offers `create-`, `get-` and `delete-form-type`, no update.
- DataZone's IAM reach and its lineage lookup (read 2026-11-10, for Stage 19 verification ii's negative,
  decision 17 and verification v): the Service Reference's DataZone JSON, `v1.5`, 278 actions, gives
  `StartDataSourceRun` no resource type and no condition key and maps `datazone:projectId` to no action:
  <https://servicereference.us-east-1.amazonaws.com/v1/datazone/datazone.json>; the HTML Service
  Authorization Reference answered its title alone to the fetch:
  <https://docs.aws.amazon.com/service-authorization/latest/reference/list_amazondatazone.html>;
  `StartDataSourceRun`'s page says nothing on who may call it:
  <https://docs.aws.amazon.com/datazone/latest/APIReference/API_StartDataSourceRun.html>; `GetLineageNode`
  takes a node's generated id or its `sourceIdentifier` (`SUP-347`):
  <https://docs.aws.amazon.com/datazone/latest/APIReference/API_GetLineageNode.html>.
- The CI/CD CLI's catalog export and import (read 2026-10-28, for Stage 19 0.9 and pass 3): the
  manifest's `catalog` content, the same-name assumption, the asynchronous listing failure, and the
  stages in different domains, accounts and Regions:
  <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/blob/main/README.md>,
  <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/blob/main/docs/manifest.md>,
  <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/blob/main/docs/cli-commands.md>,
  <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/blob/main/docs/catalog-import-export-guide.md>;
  the stages, each its own project, and the application resources the page names:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/cicd.html>; 1.0.9 still the
  latest on PyPI: <https://pypi.org/project/aws-smus-cicd-cli/>. Read again 2026-11-11 for Stage 19
  decision 18: the guide, the manifest's page and the user guide's page, on where the business catalog
  is authored, what the export takes, how the import matches and publishes, and stages sharing a domain.
- The lakehouse in SageMaker Unified Studio (read 2026-10-28, for Stage 19 question 3): catalogs mounted
  as databases in Redshift, RMS and federated catalogs, the project profiles the lakehouse needs, *Query
  with Amazon Redshift*, *Publish to catalog*:
  <https://docs.aws.amazon.com/sagemaker-lakehouse-architecture/latest/userguide/lakehouse-how.html>,
  <https://docs.aws.amazon.com/sagemaker-lakehouse-architecture/latest/userguide/onboarding-data-sagemaker-lakehouse.html>,
  <https://docs.aws.amazon.com/sagemaker-lakehouse-architecture/latest/userguide/lakehouse-get-started.html>,
  <https://docs.aws.amazon.com/sagemaker-lakehouse-architecture/latest/userguide/rms-integration.html>,
  <https://docs.aws.amazon.com/sagemaker-lakehouse-architecture/latest/userguide/lakehouse-publish.html>;
  the blueprints `RedshiftServerless`, `LakehouseCatalog` and `DataLake`, and the SQL analytics profile:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/supported-blueprints.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/sql-analytics.html>; the
  Redshift compute connection and its prerequisites (the tags, the `RedshiftDbUser` tag across accounts,
  the VPC rule): <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/compute-redshift.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/compute-prerequisite-redshift.html>.

- S3 Access Grants locations — registering a location (the location role's trust to `access-grants.s3.amazonaws.com`, the `s3:AccessGrantsInstanceArn` self-restriction pattern, and the KMS `Decrypt`/`GenerateDataKey` statement the location role needs for SSE-KMS data — Stage 16 step 2.1's shape); Access Grants assumes the location's role to vend a grantee's credentials, which is why the vended session's ARN names the access role: <https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-grants-location-register.html>, <https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-grants-location.html>. Read 2026-08-26.

- SageMaker Unified Studio access-control patterns (admin guide) — the role taxonomy (domain execution, provisioning, manage-access, project user role) and the two documented access patterns for external data (direct IAM on the project role vs catalog subscription): <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/security-accesss-control-patterns.html>. Read 2026-08-26.

- SageMaker Catalog discoverability and governance for S3 general-purpose buckets (AWS Big Data blog, 2025-08-21) — the end-to-end S3 publish/subscribe walk-through, with the S3 Access Grants boto3 plugin as the notebook consumption path: <https://aws.amazon.com/blogs/big-data/amazon-sagemaker-catalog-expands-discoverability-and-governance-for-amazon-s3-general-purpose-buckets/>. Read 2026-08-26.

- MLOps foundation roadmap for enterprises with Amazon SageMaker (the AWS account model behind D17: an experimentation account with Studio, a dev account, and a tooling account holding the Model Registry and ECR): <https://aws.amazon.com/blogs/machine-learning/mlops-foundation-roadmap-for-enterprises-with-amazon-sagemaker/>.

- `aws-samples/amazon-sagemaker-secure-mlops` (the three-account reference used to check D17: only the development account runs Studio; staging and production are deployment targets, with read-only access for data scientists in staging): <https://github.com/aws-samples/amazon-sagemaker-secure-mlops>.

- MLOps Workload Orchestrator - multi-account architecture (dev/staging/production separated by Organizational Unit): <https://docs.aws.amazon.com/solutions/latest/mlops-workload-orchestrator/architecture-overview.html>.

- Instance types available for SageMaker Studio: <https://docs.aws.amazon.com/sagemaker/latest/dg/notebooks-available-instance-types.html>.

- SageMaker Studio notebooks with G5 instances in South America (São Paulo): <https://aws.amazon.com/about-aws/whats-new/2023/07/amazon-sagemaker-studio-notebooks-g5-instance-south-america-sao-paulo-region>.

- SageMaker Studio notebooks support P5.4xl instance types: <https://aws.amazon.com/about-aws/whats-new/2026/01/p5.4xl-new-launch-sagemaker-studio-notebooks/>.

- Amazon EFS: <https://docs.aws.amazon.com/efs/latest/ug/whatisefs.html>.

- EFS lifecycle management (Infrequent Access storage class — makes a persistent EFS cost cents at lab scale): <https://docs.aws.amazon.com/efs/latest/ug/lifecycle-management-efs.html>.

- AWS DataSync (S3 <-> EFS synchronisation): <https://docs.aws.amazon.com/datasync/latest/userguide/what-is-datasync.html>.

- S3 Access Grants — the laptop→project-storage strategy (`s3-read-write/`, the
  `VendProjectStorageCredentials` statement); four facts, all read 2026-08-23:
  - *The model* — instances (one per account × Region, named `default`), locations (a registered
    prefix with an IAM role the service assumes), grants (grantee × prefix × permission), and
    `GetDataAccess` vending credentials scoped to the granted prefix:
    <https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-grants.html> and
    <https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-grants-data.html>.
  - *The vend call* — `GetDataAccess` (s3control), its `Permission`/`Privilege`/`DurationSeconds`
    (900–43200 s) parameters: <https://docs.aws.amazon.com/AmazonS3/latest/API/API_control_GetDataAccess.html>.
  - *Why not the DataZone vending API* — AWS's own `sagemaker-studio` SDK (PyPI, no public repo)
    marks its `GetEnvironmentCredentials`-based method deprecated — "*uses GetEnvironmentCredentials
    which is being removed*" — and delegates to `GetConnection(withSecret=True)` on the project's
    `project.iam` connection; the library README also documents laptop use via a named profile.
    Strategy 1-B's anchor if 1-A falls through: <https://pypi.org/project/sagemaker-studio/> and
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/python-library.html>, with
    `GetConnection` at <https://docs.aws.amazon.com/datazone/latest/APIReference/API_GetConnection.html>.
  - *The price*, written only in the Price List offer file — USD 0.03 per 1,000 non-delete AG
    requests, both Regions, while the pricing page, user guide and FAQ say nothing (`docs/PRICING.md`
    §5's row; Lesson 6): <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonS3/current/us-west-2/index.json>.

- JupyterLab lifecycle configurations — how the proxy variables reach a stock image (read 2026-09-05
  for Stage 6c step 5.6). A lifecycle configuration is created with the CLI and attached by updating
  the domain's or user profile's `UserSettings`, but for SageMaker Unified Studio, attaching it to the
  SageMaker AI domain and user profile through the CLI is documented as not supported: the console is
  the path. The sentence this row used to end on — that a custom image avoids the question by carrying
  the variables as `ContainerEnvironmentVariables` — was **measured false on 2026-09-10** (Stage 6d step
  2.2): the map's values cap at 256 characters and this estate's `NO_PROXY` is 1,442, so the
  lifecycle configuration is back as a candidate rather than as the alternative to one:
  <https://docs.aws.amazon.com/sagemaker/latest/dg/jl-lcc.html> and
  <https://docs.aws.amazon.com/sagemaker/latest/dg/jl-lcc-create.html>.

- Bring your own image to SageMaker Unified Studio — the BYOI path Stage 6d step 2 walks (read
  2026-09-10). The overview and its Dockerfile specifications (`FROM
  public.ecr.aws/sagemaker/sagemaker-distribution` ≥ `2.6-cpu`, no `ENTRYPOINT`):
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/byoi.html> and
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/byoi-specifications.html>. The
  procedure hands the attach step to the SageMaker AI guide — *"you must attach your custom image to
  your SageMaker AI domain"*, the per-project domain `Tooling` provisions:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/byoi-how-to.html> and
  <https://docs.aws.amazon.com/sagemaker/latest/dg/studio-updated-byoi-how-to-attach-to-domain.html>.
  The CLI sequence behind the console wizard — `create-image` with a `--role-arn`, `create-image-version`
  from the ECR URI, `create-app-image-config`, then `update-domain` with `CustomImages` — is written out
  only on the Studio Classic page:
  <https://docs.aws.amazon.com/sagemaker/latest/dg/studio-byoi-create.html>.

- Detach and clean up custom image resources — the ordering a version bump obeys (read 2026-09-11,
  Stage 6d step 2's first bump). Two sentences decide the procedure: *"You must first detach your custom
  image from your domain before deleting the image from the SageMaker AI image store. If not, you may
  experience errors while viewing your domain information or attaching new custom images to your
  domain"* — a deferred failure rather than a refusal, and it lands on the re-attach — and *"Before you
  can update the custom images, you must delete all of the applications in your domain"*, which made a
  running app a precondition on both the detach and the re-attach, until four writes with apps running
  were accepted on 2026-10-15 (Stage 8 decision 7):
  <https://docs.aws.amazon.com/sagemaker/latest/dg/studio-updated-byoi-how-to-detach-from-domain.html>,
  reached from
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/byoi-clean-up.html>.

- Code spaces in Identity Center domains — the user-guide page behind the default JupyterLab space (read
  2026-09-13). Spaces are created from the *Spaces* tab of the *Compute* page, every space the portal
  creates is private, and the page derives the user profile id from the default space's name (the string
  after `default-`). Its delete procedure carries the note *"You cannot delete the default JupyterLab
  space in Amazon SageMaker Unified Studio"*, and no setting on the page lets an administrator skip that
  space: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/code-spaces-idc.html>. The
  *Manage Tooling blueprint parameters* page, re-read the same day, describes `enableSpaces` as enabling
  private compute spaces and names no parameter for the default space; the Tooling template gates the
  whole SageMaker AI domain on `enableSpaces` (condition `sageMakerDomainRequired`):
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/manage-tooling-blueprint.html>.

- `ContainerConfig` — the constraint that decided Stage 6d step 2.2 (read 2026-09-10).
  `ContainerEnvironmentVariables` is *"Map Entries: … Maximum number of 25 items"* with *"Key Length
  Constraints: … Maximum length of 256"* and the same cap on each value, which no BYOI page mentions:
  <https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_ContainerConfig.html>.

- Image versions, their aliases and their lifecycle — Stage 8 decisions 7 and 18 (read 2026-10-14). A
  domain's `CustomImage` names an image, an optional version number and a configuration, with no alias:
  <https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_CustomImage.html>. A space's
  `ResourceSpec` takes a semver-shaped `SageMakerImageVersionAlias`, and a version ARN outranks an image
  ARN: <https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_ResourceSpec.html>. A version is
  created with aliases and a `VendorGuidance`, and both change in place later (`TO_BE_ARCHIVED` archives a
  custom version after three months):
  <https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_CreateImageVersion.html> and
  <https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_UpdateImageVersion.html>. Neither launch
  page says what the image picker lists for a custom image with several versions:
  <https://docs.aws.amazon.com/sagemaker/latest/dg/studio-updated-byoi-how-to-launch.html> and
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/byoi-launch-custom-image.html>.
  Provider 6.64.0's resource, keyed by name and version number:
  <https://github.com/hashicorp/terraform-provider-aws/blob/v6.64.0/internal/service/sagemaker/image_version.go>.

- VS Code's own two pages, consumed by Stage 6d step 7.8 (read 2026-09-11). **UI versus workspace
  extensions** is what decides where an extension installs — *"These extensions contribute to the VS Code
  user interface and are always run on the user's local machine"* against *"These extensions are run on
  the same machine as where the workspace is located"*, declared by `extensionKind` in the manifest:
  <https://code.visualstudio.com/api/advanced-topics/remote-extensions>. The Remote - SSH page carries the
  sentence that explains why a session works with both Microsoft names refused by the compute plane —
  *"By default, the Remote - SSH will attempt to download on the remote host, and fail back to downloading
  VS Code Server locally and transferring it remotely once a connection is established"*:
  <https://code.visualstudio.com/docs/remote/ssh>.

- The VS Code download service, used to pin a client to the version the SageMaker image carries (read
  2026-09-11). `https://update.code.visualstudio.com/<version>/<platform>/stable` redirects to the CDN,
  and `api/versions/commit:<commit>/<platform>/stable` answers with that build's own `sha256hash`, which
  is what lets `remote-ide.md` §W verify a download instead of trusting it:
  <https://update.code.visualstudio.com/api/versions/commit:974500e64f0d1cfdf7c9821a2a51c2cb3bf0e561/win32-x64-archive/stable>.
  `api/versions/<version>/<platform>/stable` answers the same shape without a commit, and is how §W's
  **`darwin-arm64`** row was read the same day: the platform tokens are `win32-x64-archive`,
  `win32-arm64-archive` and `darwin-arm64`, all three resolving to commit
  `974500e64f0d1cfdf7c9821a2a51c2cb3bf0e561` for `1.119.1`, and the API returned the two Windows hashes
  this file's runbook already carried — the control on the macOS one.

- **VS Code Portable Mode, and the setting that keeps a pinned client pinned** (read 2026-09-11), which
  is what §W's macOS half rests on. Portable Mode is a folder, and where it goes differs by platform: a
  `data` folder inside the installation on Windows and Linux, and on macOS a `code-portable-data` folder
  placed as a sibling of the application, since the bundle cannot hold it. The same page carries the two
  macOS facts a pin depends on — it *"won't work if your application is in quarantine"*, the state a
  browser download arrives in, and automatic updates keep working there with nothing extra configured:
  <https://code.visualstudio.com/docs/editor/portable>. So a macOS client holds `1.119.1` only while
  updates are off, which the FAQ's own instruction covers by setting Update: Mode (`update.mode`) to
  `none`: <https://code.visualstudio.com/docs/supporting/FAQ>.

- **Amazon Q Developer**, the pages [Stage 6d](plan/stages/stage-06d-unified-studio-remainder.md) step 10
  was planned from, read 2026-09-12. *Tiers of service* — the Free tier signs a third-party IDE in with a
  Builder ID only, while IAM credentials serve the console and AWS coding environments:
  <https://docs.aws.amazon.com/amazonq/latest/qdeveloper-ug/q-tiers.html>. *Data storage* — Q *"stores
  your questions, its responses, and additional context"*, at the Free tier in `us-east-1`:
  <https://docs.aws.amazon.com/amazonq/latest/qdeveloper-ug/data-storage.html>. *Data encryption* — AWS
  owned keys, customer managed keys for Pro IdC users only:
  <https://docs.aws.amazon.com/amazonq/latest/qdeveloper-ug/data-encryption.html>. *Service
  improvement* — Free tier content may be used, *"for model training"* among other uses, and the
  opt-out in an IDE is the IDE's setting rather than the Organizations AI services opt-out policy:
  <https://docs.aws.amazon.com/amazonq/latest/qdeveloper-ug/service-improvement.html> and
  <https://docs.aws.amazon.com/amazonq/latest/qdeveloper-ug/opt-out-IDE.html>. *Cross-region
  processing* — *"powered by Amazon Bedrock"*, US inference in `us-east-1`, `us-west-2` and `us-east-2`:
  <https://docs.aws.amazon.com/amazonq/latest/qdeveloper-ug/cross-region-processing.html>. *Selecting a
  model for chat in IDEs* — Claude Sonnet 3.7 and Claude Sonnet 4, the second the default, on the day
  read: <https://docs.aws.amazon.com/amazonq/latest/qdeveloper-ug/q-in-ides-chat-models.html>. *Interface
  endpoints* — `com.amazonaws.us-east-1.codewhisperer` exists in `us-east-1` alone:
  <https://docs.aws.amazon.com/amazonq/latest/qdeveloper-ug/vpc-interface-endpoints.html>. *User
  permissions* — `q:PassRequest` is what lets Amazon Q act with the caller's credentials:
  <https://docs.aws.amazon.com/amazonq/latest/qdeveloper-ug/id-based-policy-examples-users.html>. *Pro
  Region support* — the console and profile in `us-east-1` and `eu-central-1` only, data stored where the
  profile is: <https://docs.aws.amazon.com/amazonq/latest/qdeveloper-ug/q-admin-setup-subscribe-regions.html>.
  On the SageMaker side: *Set up Amazon Q Developer for your users* — *"Amazon Q Developer in Studio
  doesn't use user content to improve the service, regardless of whether you use the Free-tier or
  Pro-tier subscription"*, the two Free-tier actions, and `AmazonQSettings` for Pro:
  <https://docs.aws.amazon.com/sagemaker/latest/dg/studio-updated-amazon-q-admin-guide-set-up.html>;
  and *Generative AI assistance in Amazon SageMaker Unified Studio* — the Free tier on by default, and
  the deny pair and SSM parameters that turn it off:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/amazonq.html>.
- **Amazon Bedrock data protection**, the pages [Stage 6e](plan/stages/stage-06e-claude-code-bedrock.md)
  step 7 is written from (read 2026-09-11). *Abuse detection* carries the sentence that answers the
  requirement — *"Amazon Bedrock uses a zero operator access (ZOA) data security model … Also, Amazon
  Bedrock uses a zero data retention (ZDR) data security model. This means that by default, Amazon
  Bedrock does not store model inputs or outputs"* — and, in the same page, the **per-model exceptions**
  that make the answer a measurement rather than a property of the service:
  <https://docs.aws.amazon.com/bedrock/latest/userguide/abuse-detection.html>. *Data retention* carries
  the mode scale (`none < default < aws_review < provider_data_share`), the `allowed_modes` field that
  says which a given model admits, the statement that content sharing with model providers *"is not
  supported today"*, and the SCP shape that pins an organization to `none` through the
  `bedrock:DataRetentionMode` condition key:
  <https://docs.aws.amazon.com/bedrock/latest/userguide/data-retention.html>. *Data protection* carries
  the deployment-account argument — *"Because the model providers don't have access to those accounts,
  they don't have access to Amazon Bedrock logs or to customer prompts and completions"*:
  <https://docs.aws.amazon.com/bedrock/latest/userguide/data-protection.html>. **Abuse detection
  re-read 2026-10-11** for Stage 6e decision 17: the Claude models it names as retaining are still
  Fable 5 and Fable 5.1 alone, so Opus, Sonnet and Haiku 5.5 are outside 7.5's deny.

- **Amazon Bedrock model lifecycle**, the pages Stage 6e decision 17 is written from (read
  2026-10-11). The page for models launched before 2026-09-07 carries the table with Claude Sonnet 4.5's
  dates (legacy 2026-10-08, public extended access 2027-01-08, end of life 2027-04-08), the higher price
  the provider sets during public extended access, and the rule that existing customers may lose
  access to a Legacy model after 15 days of inactivity:
  <https://docs.aws.amazon.com/bedrock/latest/userguide/model-lifecycle-legacy.html>. The page for
  later models replaces the extended-access phase with a per-model EOL floor on the model card:
  <https://docs.aws.amazon.com/bedrock/latest/userguide/model-lifecycle.html>. `GetFoundationModel`
  returns the same dates in `modelLifecycle` (`legacyTime`, `publicExtendedAccessTime`,
  `endOfLifeTime`), which is what `./aws/bedrock-scope.py` `BS-8` reads.

- **Amazon Bedrock: the endpoints, the logging and the CloudTrail shape** (read 2026-09-11). The
  PrivateLink page gives the interface endpoint service names — `com.amazonaws.<region>.bedrock` and
  `com.amazonaws.<region>.bedrock-runtime` among them — and the default endpoint policy that allows every
  action until it is narrowed:
  <https://docs.aws.amazon.com/bedrock/latest/userguide/vpc-interface-endpoints.html>. Model invocation
  logging is *"disabled by default"* and writes the full request and response bodies to a bucket or log
  group in the same account and Region, which is the trade Stage 6e step 7.4 weighs:
  <https://docs.aws.amazon.com/bedrock/latest/userguide/model-invocation-logging.html>. CloudTrail logs
  `InvokeModel` and `InvokeModelWithResponseStream` as **management events**, and the worked example
  shows `requestParameters` carrying `modelId` alone with `responseElements` null — attribution without
  content: <https://docs.aws.amazon.com/bedrock/latest/userguide/logging-using-cloudtrail.html>. The
  model-access form's fields (`companyName`, `companyWebsite`, `intendedUsers`, `industryOption`,
  `otherIndustryOption`, `useCases`) are in the API reference:
  <https://docs.aws.amazon.com/bedrock/latest/APIReference/API_PutUseCaseForModelAccess.html>. The
  CloudTrail page, read again 2026-11-22, says CloudTrail *"captures all API calls for Amazon Bedrock as
  events"* and says nothing of a call Bedrock refuses (`SUP-427`).

- **`ListInferenceProfiles`**, read 2026-10-19 for `aws/bedrock-usage.py`: `typeEquals` names
  `SYSTEM_DEFINED` and `APPLICATION` and states no default, and each summary's `models` carries one
  `modelArn` per entry:
  <https://docs.aws.amazon.com/bedrock/latest/APIReference/API_ListInferenceProfiles.html>.

- **`InvokeModel`'s errors**, read 2026-10-20 for the reading `lessons.md` records from Stage 17 decision
  11, an unknown application inference profile id refused before authorization: the API reference lists
  `AccessDeniedException` (403) and `ValidationException` (400), and the troubleshooting page gives each a
  cause and a solution; neither page carries the message *"The provided model identifier is invalid"* or
  says which check comes first:
  <https://docs.aws.amazon.com/bedrock/latest/APIReference/API_runtime_InvokeModel.html>,
  <https://docs.aws.amazon.com/bedrock/latest/userguide/troubleshooting-api-error-codes.html>.

- **Claude Code on Amazon Bedrock**, the vendor's own setup page (read 2026-09-11): the environment
  variables (`CLAUDE_CODE_USE_BEDROCK`, `AWS_REGION`, `ANTHROPIC_MODEL`, `ANTHROPIC_DEFAULT_OPUS_MODEL`,
  `ANTHROPIC_DEFAULT_HAIKU_MODEL`), the IAM policy with its four `bedrock:` actions and the marketplace
  pair, the `us.`/`global.` inference-profile prefixes, and the two sentences Stage 6e turned into steps —
  the use-case form where *"access is granted immediately after submission"*, and the background-task
  model, which on Bedrock is **the default Sonnet** rather than a Haiku:
  <https://code.claude.com/docs/en/amazon-bedrock>. **Re-read 2026-09-11 for Stage 6e's §M**: the same
  page gives the console path in four steps — Bedrock console, **Model catalog**, select an Anthropic
  model, complete the form — and four facts the runbook needed. `GetInferenceProfile` resolves an
  **application** inference profile to its backing model, a case a system-profile deployment does not
  have; the login wizard and `/setup-bedrock` write to `~/.claude/settings.json`, which managed
  settings sit above; a pin older than the client's default makes Claude Code **offer to update it**
  and write to that same file; and **WebSearch is unavailable on Bedrock** while `/logout` is
  unavailable because authentication is the AWS credential chain. The extension's third-party path —
  *Disable Login Prompt*, then the provider's own settings in `~/.claude/settings.json` — is on the VS
  Code page: <https://code.claude.com/docs/en/vs-code>.

- **What Claude Code sends, and to whom** (read 2026-09-11), the two pages that decide whether an
  Anthropic host is reachable at all from a space. *Data usage* carries the per-provider default table:
  on Amazon Bedrock, metrics, error reports and `/feedback` are **off by default**, session quality
  surveys are **on**, and `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` closes the last of them:
  <https://code.claude.com/docs/en/data-usage>. *Enterprise network configuration* carries the URL
  allow-list and the sentence that survives a provider switch — the WebFetch domain safety check calls
  `api.anthropic.com` *"regardless of which model provider you use"* unless `skipWebFetchPreflight` is
  set: <https://code.claude.com/docs/en/network-config>. The managed settings file, which is where an
  institution puts a configuration a user cannot override, is `/etc/claude-code/managed-settings.json` on
  Linux: <https://code.claude.com/docs/en/managed-settings>. **The host table re-read 2026-09-19** for the
  four names now on `sandbox-foundation`: `platform.claude.com` carries the OAuth token exchange, refresh
  and revocation for a **claude.ai** sign-in as well as a Console one, so neither account type signs in
  without it; `mcp-proxy.anthropic.com` carries claude.ai's MCP connectors, *"enabled by default for
  claude.ai-authenticated users"*; and the two Datadog intakes are reached *"only when the CLI uses the
  Anthropic API directly, never for Amazon Bedrock"*, which is the provider switch turning a quiet host
  loud.

- **Claude Code authentication** (read 2026-09-19, for the direct-API measurement the four Anthropic names
  on `sandbox-foundation` were opened for): <https://code.claude.com/docs/en/iam>. The credential
  precedence puts cloud-provider credentials first *when* `CLAUDE_CODE_USE_BEDROCK` is set and subscription
  OAuth from `/login` last, so removing that key is what moves a session to the direct API and nothing else
  has to change. A machine with no reachable callback is covered: when the browser shows a code instead of
  redirecting, it is pasted at the terminal's prompt, and the page names *"WSL2, SSH sessions, and
  containers"* as where that happens — so a space is not blocked by the loopback. On Linux the login is
  stored at `~/.claude/.credentials.json`, mode `0600`, which in a space dies with it. `claude setup-token`
  mints a **one-year** OAuth token for environments without a browser, which is the long-lived credential
  principle 2 admits nowhere in this estate, so it is refused here for the same reason
  `AWS_BEARER_TOKEN_BEDROCK` is.

- **The AI/ML menu of a SageMaker Unified Studio project** (read 2026-10-12 for Stage 17): the user
  guide's machine-learning section, one page per entry of the portal's menu — the overview
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/sagemaker.html>; JumpStart's *Discover models*
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/sagemaker-discover-models.html>; *Build models*
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/sagemaker-build-models.html>; *Train models*
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/sagemaker-train-models.html>; *Register models*
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/sagemaker-register-models.xml.html>; *Deploy models*
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/sagemaker-deploy-models.html>; *Pipelines*
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/sagemaker-pipelines.html>; *HyperPod clusters*
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/sagemaker-hyperpods.html>; *Partner AI apps*
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/sagemaker-partner-apps.html>; *Experiments* (MLflow)
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/sagemaker-experiments.xml.html>; the XGBoost recipe, whose dataset is a CSV fetched from
  `raw.githubusercontent.com` (Stage 17 decision 3's choice, taken 2026-10-12) <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/sagemaker-xgboost-recipe.html>;
  the Bedrock IDE's getting-started page, where the Generative AI menu's app kinds are listed (prompt,
  guardrail, chat agent, flow, evaluation, knowledge base, function) <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/getting-started-use-amazon-bedrock-ide.html>;
  Identity Center domains <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/sagemaker-identity-center-based-domains.html>; the guide's table of
  contents <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/toc-contents.json>.

- **The admin guide pages Stage 17 reads against** (read 2026-10-12): the capabilities list
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/all-capabilities.html>; the supported blueprints (`MLExperiments` an OnDemand MLflow tracking
  server, `MLflowApp` an MLflow App) <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/supported-blueprints.html>; project profiles
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/project-profiles.html>; the Tooling blueprint's parameters, among them `enableNetworkIsolation`,
  documented as network isolation for training and deployed inference containers
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/manage-tooling-blueprint.html>; the key permissions a project's provisioned resources need, which
  name no MLflow statement <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/sagemaker-unified-studio-provisioned-resources-key-permissions.html>; the
  admin guide's table of contents <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/toc-contents.json>.

- **SageMaker with MLflow** (read 2026-10-12): the overview, which says to prefer MLflow Apps over tracking
  servers <https://docs.aws.amazon.com/sagemaker/latest/dg/mlflow.html>; the app setup <https://docs.aws.amazon.com/sagemaker/latest/dg/mlflow-app-setup.html>, whose *create app* and
  *prerequisites* pages returned only their headings that day, in `.html` and `.md`, so the parameters
  were read on the API reference <https://docs.aws.amazon.com/sagemaker/latest/dg/mlflow-app-setup-create-app.html>,
  <https://docs.aws.amazon.com/sagemaker/latest/dg/mlflow-app-setup-prerequisites.md> (the China-partition mirror of the create-app page was tried
  for the same reason <https://docs.amazonaws.cn/en_us/sagemaker/latest/dg/mlflow-app-setup-create-app.html>);
  the interface endpoint pages, where the tracking server's service name is
  `aws.sagemaker.<region>.experiments`, the MLflow App's is `aws.sagemaker.<region>.mlflow`, and the
  presigned URL travels through the SageMaker API endpoint <https://docs.aws.amazon.com/sagemaker/latest/dg/mlflow-interface-endpoint.html>,
  <https://docs.aws.amazon.com/sagemaker/latest/dg/mlflow-interface-endpoint-create.html>; `CreateMlflowApp` (`Name`, `ArtifactStoreUri`, `RoleArn`,
  `ModelRegistrationMode`, `AccountDefaultStatus`, `DefaultDomainIdList`, `WeeklyMaintenanceWindowStart`,
  `Tags`) <https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_CreateMlflowApp.html>; the launch
  post of 2025-12-02, which prices the serverless MLflow at no additional cost beyond the artifact store
  <https://aws.amazon.com/blogs/aws/accelerate-ai-development-using-amazon-sagemaker-ai-with-serverless-mlflow>.

- **The project role's managed policy** `SageMakerStudioProjectRoleMachineLearningPolicy` (read
  2026-10-12: v44, last edited 2026-09-14): `SageMakerCreatePermissions` is conditioned on the principal
  tag `EnableSageMakerMLWorkloadsPermissions = true` and on the resource's project tag matching the
  caller's; `SageMakerTagPermissions` lets `AddTags` write only `ProjectUserTag*`, `sagemaker*`,
  `sm-jumpstart*` and `endpoint-has-jumpstart-model`, never `AmazonDataZone*`;
  `SageMakerMlflowServerlessPermission` admits `CreateMlflowApp` on the project's tag; no statement names
  `lambda:` or `bedrock:`:
  <https://docs.aws.amazon.com/aws-managed-policy/latest/reference/SageMakerStudioProjectRoleMachineLearningPolicy.html>.
- **The same policy's documentation, re-read 2026-10-17** after Stage 17's first run read v45 in Sandbox:
  the reference page above still showed v44, last edited 2026-09-14, with `SageMakerCreatePermissions`
  at 14 actions, `SageMakerTagPermissions` at 2 and `SageMakerMlflowServerlessPermission` at 6; the admin
  guide's table of managed-policy updates, whose newest row for this policy is 2026-06-25 (Feature Store,
  the public model hub, pipeline schedules):
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/security-iam-awsmanpol-updates.html>.
  Read again the same evening against the user's `diff` of v44 and v45, still at v44:
  `DataZoneUserPermissions` holds nine actions ending in `datazone:*Compute*` on `Resource` `*`, and
  `ConsumerS3AGPermission` holds `s3:GetAccessGrantsInstanceForPrefix`, `s3:GetDataAccess`,
  `s3:ListCallerAccessGrants` and `ram:GetResourceShareInvitations` (the Stage 17 log names the change).
- **The quota requests' missing output** (read 2026-10-17): AWS CLI v2 sends its output through `less`,
  with the `FRX` flags only when `LESS` is unset, and `--no-cli-pager`, `cli_pager` or `AWS_PAGER` turn
  it off <https://docs.aws.amazon.com/cli/latest/userguide/cli-usage-pagination.html>; oh-my-zsh sets
  `LESS=-R` when it is unset <https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/lib/misc.zsh>.
- **The MLflow App's door, for Stage 17 pass 1** (read 2026-10-17): the interface endpoint pages above,
  re-read, name the service `aws.sagemaker.<region>.mlflow` and no hostname; an endpoint policy may be
  attached to the MLflow endpoints, and an MLflow App's calls are authorized as
  `sagemaker:CallMlflowAppApi` on `mlflow-app/*`
  <https://docs.aws.amazon.com/sagemaker/latest/dg/mlflow-private-link-policy.html>. The client's
  hostname is read in `sagemaker-mlflow` 0.5.0's `_get_endpoint`: `https://mlflow.sagemaker.<region>.app.aws`
  for an `mlflow-app` ARN and `https://<region>.experiments.sagemaker.aws` for a tracking server, unless
  `SAGEMAKER_MLFLOW_CUSTOM_ENDPOINT` names another (the wheel listed below).

- **SageMaker AI pricing** (read 2026-10-12): the public page <https://aws.amazon.com/sagemaker/ai/pricing/>,
  and the `AmazonSageMaker` offer file for `us-west-2`, published `2026-10-12T18:05:38Z`, which gave
  `PRICING.md` §8's rows of that date — the `ml.m5.large` instance rows, the MLflow tracking-server sizes
  and storage, the HyperPod `Cluster:` and `PartnerApp-*` SKUs, and no usage type for the MLflow App:
  <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonSageMaker/current/us-west-2/index.json>.
- **The Bedrock IDE's knowledge base and chat agent** (read 2026-10-12 for Stage 17 pass 7): the
  component's page, with its configuration (the embeddings model, the vector store created on the user's
  behalf among OpenSearch Serverless, S3 Vectors and Neptune Analytics, chunking, parsing)
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/creating-a-knowledge-base-component.html>;
  its sources: local files (PDF, Markdown, text, Office, HTML and CSV at 50 MB a file and 50 files)
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/data-source-document.html>,
  a web crawler of up to ten seed URLs under `robots.txt`
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/data-source-document-web-crawler.html>,
  and the project's S3 prefix, Redshift tables and Lakehouse catalog, read with the project user role
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/data-source-project.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/data-sources.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/data-s3.html>;
  the manual sync <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/kb-sync.html>
  and the project as the component's boundary
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/kb-security-boundaries.html>;
  the chat agent app <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/create-chat-app.html>,
  its components <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/create-chat-app-with-components.html>,
  the knowledge base as its *Data*
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/add-kb-component-chat-app.html>,
  its deploy, aliases and versions <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/app-deploy.html>,
  and its share, which deploys a snapshot, publishes the app to the catalog and cannot be withdrawn
  without deleting the app <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/app-share.html>;
  the prompts page <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/explore-prompts.html>.

- **Amazon Bedrock Knowledge Bases** (read 2026-10-12): the setup page
  <https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-setup.html> and the supported
  models and stores, the embeddings models (`amazon.titan-embed-text-v2:0` at 256, 512 or 1024
  dimensions, `amazon.titan-embed-text-v1`, Cohere's two) and the vector stores (OpenSearch Serverless
  and managed, S3 Vectors, Aurora, Neptune Analytics, Pinecone, Redis, MongoDB Atlas)
  <https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-supported.html>.

- **`IngestionJobStatistics`**, read 2026-10-20 for Stage 17's risk that a sync indexes part of the
  runbooks: an ingestion job counts the source documents it scanned (new, updated and unchanged), indexed
  as new or as modified, failed, skipped and deleted, and the metadata files it scanned and modified:
  <https://docs.aws.amazon.com/bedrock/latest/APIReference/API_agent_IngestionJobStatistics.html>.

- **Amazon S3 Vectors** (read 2026-10-12), which names Amazon Bedrock in SageMaker Unified Studio
  knowledge bases among its uses <https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-vectors.html>.

- **OpenSearch Serverless capacity** (read 2026-10-12): the scaling page, where a classic collection holds
  a minimum of 1 OCU in dev/test and 2 in production and a next-generation collection scales to zero after
  ten idle minutes <https://docs.aws.amazon.com/opensearch-service/latest/developerguide/serverless-scaling.html>;
  the pricing page, which gives no Oregon figure by itself <https://aws.amazon.com/opensearch-service/pricing/>.

- **The offer files behind `PRICING.md` §5's knowledge-base rows** (read 2026-10-12): `AmazonBedrock`
  (published `2026-10-10T18:22:42Z`)
  <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonBedrock/current/us-west-2/index.json>,
  `AmazonES` (`2026-09-27T12:24:24Z`)
  <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonES/current/us-west-2/index.json> and
  `AmazonS3` (`2026-10-12T17:53:18Z`)
  <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonS3/current/us-west-2/index.json>.

- **What Stage 17 pass 0's scripts were written against** (read 2026-10-17):
  - The XGBoost recipe, re-read: `image_uris.retrieve(framework="xgboost", region=region,
    version="1.7-1")`, the SDK 2.x `Estimator` on `ml.m5.xlarge` with the hyperparameters step 2.2 names,
    `ml.m5.large` for the endpoint, `mlflow.register_model` on the job's `model.tar.gz` with no
    `log_model`, and `%pip install --upgrade sagemaker` unpinned
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/sagemaker-xgboost-recipe.html>;
    its CSV, fetched that day (7,043 rows, 970,457 bytes)
    <https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv>.
  - The interface endpoints' metrics, which `ML-5` and `ML-9` read: the namespace
    `AWS/PrivateLinkEndpoints`, `BytesProcessed` among five metrics, published only for a minute with
    traffic, the dimensions `Endpoint Type`, `Service Name`, `Subnet Id`, `VPC Endpoint Id` and `VPC Id` in
    two combinations, no unit stated
    <https://docs.aws.amazon.com/vpc/latest/privatelink/privatelink-cloudwatch-metrics.html>.
  - Unread that day: the SageMaker registry paths for `us-west-2`, a server error twice
    <https://docs.aws.amazon.com/sagemaker/latest/dg-ecr-paths/ecr-us-west-2.html>; AWS's XGBoost
    algorithm pages, refused by the session's proxy
    <https://docs.aws.amazon.com/sagemaker/latest/dg/xgboost.html>,
    <https://docs.aws.amazon.com/sagemaker/latest/dg/xgboost-previous-versions.html>,
    <https://docs.aws.amazon.com/sagemaker/latest/dg/xgboost-how-it-works.html>; and the container's
    source, outside the session's GitHub scope <https://github.com/aws/sagemaker-xgboost-container>.
  - The wheels read in place of those pages: `sagemaker-core` 2.21.0, whose image table puts `xgboost`
    `1.7-1`, `3.0-5` and `3.2-0` in the repository `sagemaker-xgboost` under one `us-west-2` registry
    <https://pypi.org/project/sagemaker-core/2.21.0/>; `sagemaker-mlflow` 0.5.0, which takes an
    `mlflow-app` ARN as the tracking URI and registers the `arn` model registry store and a presigned S3
    artifact repository <https://pypi.org/project/sagemaker-mlflow/0.5.0/>; and `xgboost` 1.7.6 and 3.0.5
    and `xgboost-cpu` 3.3.0, installed in scratch environments for the model-format probe
    <https://pypi.org/project/xgboost/>, <https://pypi.org/project/xgboost-cpu/>.

- **Visual ETL in an Identity Center domain** (read 2026-10-13; documentation, nothing measured): a flow
  is authored on AWS Glue interactive sessions, Glue 4.0, 5.0 or 5.1
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/visual-etl.html>; the editor
  shows the code it generates and can convert the flow to a notebook
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/visual-etl-identity-center-domains.html>;
  *Save to project* shares the job with the project's members, and its compute runs in
  `project.spark.fineGrained` or `project.spark.compatibility` mode
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/identity-center-getting-started-visual-etl.html>.
  A saved flow is the file `<name>.vetl` in the project's repository, under `src/dataflows/` by default,
  and two routes schedule it: the editor's schedule, which needs scheduling enabled in the Tooling
  blueprint's parameters, and a workflow DAG whose `NOTEBOOK_PATH` names the `.vetl`, "the dataflow's
  notebook file"
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/identity-center-schedule-visual-etl.html>.
  The editor's schedule is an EventBridge Scheduler schedule whose target is `CreateTrainingJob`, the
  training job running the flow, and a project role under a permissions boundary needs an explicit allow
  for `GetScheduleGroup` (AWS Big Data Blog, 2025-04-30)
  <https://aws.amazon.com/blogs/big-data/unified-scheduling-for-visual-etl-flows-and-query-books-in-amazon-sagemaker-unified-studio/>.

- The SageMaker readings behind Stage 9 pass 1 (read 2026-10-16):
  - *The Service Authorization Reference for SageMaker AI*: the job creates list
    `sagemaker:VolumeKmsKeyArn`, where `terraform-modules/sagemaker-denies/` names
    `sagemaker:VolumeKmsKey`, the key 6i populated; `CreateEndpointConfig` lists
    `sagemaker:ServerlessMemorySize` and no VPC key, which is what step 3.7's deny keys on. Read on
    docs.amazonaws.cn in HTML and in its Markdown rendition, and on the zh_tw page:
    <https://docs.amazonaws.cn/en_us/service-authorization/latest/reference/list_amazonsagemaker.html>,
    <https://docs.amazonaws.cn/en_us/service-authorization/latest/reference/list_amazonsagemaker.md> and
    <https://docs.aws.amazon.com/zh_tw/service-authorization/latest/reference/list_amazonsagemaker.html>.
  - *Model Registry cross-account deployment*, re-read for step 3.2's three statements:
    <https://docs.aws.amazon.com/sagemaker/latest/dg/model-registry-deploy.md>.
  - *The project role's managed policy*: `SageMakerCrossAccountPermissions` (v44) admits
    `DescribeModelPackage`, `DescribeModelPackageGroup` and `ListModelPackages` on another account's
    resources, decision 10's project-role half:
    <https://docs.aws.amazon.com/aws-managed-policy/latest/reference/SageMakerStudioProjectRoleMachineLearningPolicy.html>.
- The SageMaker readings behind Stage 9 3.5's instance-preference rows and decision 1's scoping (read
  2026-10-20):
  - *Instance preference lists for processing jobs*: up to five types in `ProcessingClusterConfig`,
    never beside `InstanceType`; SageMaker checks the quota of every listed type and refuses the request
    when one falls short; no condition key is named:
    <https://docs.aws.amazon.com/sagemaker/latest/dg/processing-job-instance-preferences.html>.
  - *How Amazon SageMaker AI Processes Training Output*: `/opt/ml/model` and `/opt/ml/output/data` are
    each copied as one compressed tar object to the S3 location the `CreateTrainingJob` request names,
    which is why decision 1 scopes Staging's read to the model archive rather than the prefix:
    <https://docs.aws.amazon.com/sagemaker/latest/dg/your-algorithms-training-algo-output.html>.
  - *The training storage paths*: `/opt/ml/output/data` (`SM_OUTPUT_DIR`) takes any output the script
    saves and is written to S3 when the job ends, as `/opt/ml/model` (`SM_MODEL_DIR`) is:
    <https://docs.aws.amazon.com/sagemaker/latest/dg/model-train-storage-env-var-summary.html>.
- Data across accounts in SageMaker Unified Studio (read 2026-10-17, for Stage 18 steps 2.2, 7.2 and 7.3, and the question whether a Sandbox project reads what production writes). The association's share and its RAM permission: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/release-notes.html>; a governance-first account layout, a data mesh over the catalog, and two cross-account walkthroughs that create a project in each account: <https://aws.amazon.com/blogs/big-data/navigating-multi-account-deployments-in-amazon-sagemaker-unified-studio-a-governance-first-approach/>, <https://aws.amazon.com/blogs/big-data/implement-a-data-mesh-pattern-with-amazon-sagemaker-catalog-without-making-changes-to-your-applications/>, <https://aws.amazon.com/blogs/big-data/cross-account-lakehouse-governance-with-amazon-s3-tables-and-sagemaker-catalog/>, <https://aws.amazon.com/blogs/big-data/govern-amazon-redshift-data-across-accounts-with-sagemaker-unified-studio/>. Publishing: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/data-source-glue.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/create-redshift-data-source.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/discover-data.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/grant-access-to-unmanaged-asset.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/troubleshooting-issues.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/lake-formation-permissions-for-amazon-sagemaker-unified-studio.html>, <https://docs.aws.amazon.com/datazone/latest/userguide/hybrid-mode.html>, <https://docs.aws.amazon.com/datazone/latest/userguide/use-your-own-role.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/data-onboarding.html>. Subscribing: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/grant-access-to-glue-asset.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/grant-access-with-filters.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/grant-access-to-redshift-asset.html>, and the two managed policies that carry the cross-account calls: <https://docs.aws.amazon.com/aws-managed-policy/latest/reference/SageMakerStudioProjectUserRolePolicy.html>, <https://docs.aws.amazon.com/aws-managed-policy/latest/reference/AmazonDataZoneRedshiftManageAccessRolePolicy.html>. Lake Formation and Redshift with no DataZone: <https://docs.aws.amazon.com/lake-formation/latest/dg/crosss-account-how-works.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/compute-permission-mode.html>, <https://docs.aws.amazon.com/sagemaker-lakehouse-architecture/latest/userguide/lakehouse-add-catalog.html>, <https://docs.aws.amazon.com/sagemaker-lakehouse-architecture/latest/userguide/consumer-account-setup.html>, <https://docs.aws.amazon.com/redshift/latest/dg/considerations.html>, <https://docs.aws.amazon.com/redshift/latest/dg/consumer-cluster-admin.html>, <https://docs.aws.amazon.com/id_id/sagemaker-unified-studio/latest/userguide/compute-prerequisite-athena.html>.
- AWS's guidance on a non-production account reading production data (read 2026-10-17, for the same question): the ML platform whitepaper, which treats the data science account's copy as production data, the financial-services strategy, and three Well-Architected best practices, two of which ask for masked or sampled data outside production: <https://docs.aws.amazon.com/whitepapers/latest/build-secure-enterprise-ml-platform/aws-accounts.html>, <https://docs.aws.amazon.com/prescriptive-guidance/latest/strategy-unlock-value-data-financial-services/best-practices-ml-ops.html>, <https://docs.aws.amazon.com/wellarchitected/latest/analytics-lens/best-practice-2.2---create-test-data-and-provision-staging-environment..html>, <https://docs.aws.amazon.com/wellarchitected/latest/devops-guidance/anti-patterns-for-test-environment-management.html>, <https://docs.aws.amazon.com/wellarchitected/latest/machine-learning-lens/mlsec04-bp01.html>.
- SageMaker Unified Studio's releases, read 2026-10-18 for `docs/plan/upstream-releases.md`. Custom Tooling blueprints, the announcement and the admin guide's template requirements: <https://aws.amazon.com/about-aws/whats-new/2026/10/sagemaker-custom-tooling-blueprints/>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/tooling-custom-blueprints.html>. Trusted identity propagation from notebooks, and the three pages re-read the same day (the notebooks page now documents the native notebook experience and its TIP support; remote space connections are still unsupported in a TIP profile): <https://aws.amazon.com/about-aws/whats-new/2026/08/amazon-sagemaker/>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/trusted-identity-propagation.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/notebooks.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/configuring-sagemaker-unified-studio-remote-access.html>. Notebook kernels in the domain-level VPC: <https://aws.amazon.com/about-aws/whats-new/2026/04/sagemaker-unified-studio-vpc/>. CI/CD notebook promotion and manifest generation: <https://aws.amazon.com/about-aws/whats-new/2026/09/sagemaker-cicd-notebook-ai-manifest/>. ODBC for BI tools: <https://aws.amazon.com/about-aws/whats-new/2026/09/sagemaker-unified-studio-odbc-power-bi/>. Iceberg REST Catalog connections: <https://aws.amazon.com/about-aws/whats-new/2026/09/sagemaker-iceberg-rest-iam-documentdb/>. Python and Bash operators in Workflows: <https://aws.amazon.com/about-aws/whats-new/2026/09/sagemaker-workflows-python-bash/>. Git in every project tool: <https://aws.amazon.com/about-aws/whats-new/2026/07/amazon-sagemaker-unified-studio-git/>. Identity and user management for both domain types: <https://aws.amazon.com/about-aws/whats-new/2026/05/smus-identity-user-management/>. Where the Data Agent stores and infers, and the native notebooks with the agent reaching Identity Center domains on 2026-04-23: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/data-agent-data-storage.html>, <https://aws.amazon.com/about-aws/whats-new/2026/04/amazon-sagemaker-idc/>. The MLflow App's customer-managed key: <https://aws.amazon.com/about-aws/whats-new/2026/08/sagemaker-mlflow-custom-keys>. The admin guide's document history, with the managed-policy updates of 2026-08-24, 2026-09-14 and 2026-10-08: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/doc-history.html>. AWS's post of 2026-08-06 on LF-TBAC grants to Identity Center groups through TIP: <https://aws.amazon.com/blogs/big-data/scaling-fine-grained-access-control-for-enterprise-lakehouse-using-sagemaker-unified-studio-and-aws-lake-formation/>. Instance preference lists for training and processing jobs: <https://aws.amazon.com/about-aws/whats-new/2026/09/amazon-sagemaker-training-processing-instance-pref-lists/>, <https://docs.aws.amazon.com/sagemaker/latest/dg/train-instance-preferences.html>.
- A Glue table's subscription fulfilled across accounts (read 2026-10-21, for Stage 18 7.2 step 3 and
  decision 12). Lake Formation's prerequisites: version 3 of the cross-account settings to share with an
  IAM principal in another account, version 4 for hybrid access mode, no `IAMAllowedPrincipals` grant on
  a resource in Lake Formation mode, and no sharing of a catalog under Glue's service-managed key:
  <https://docs.aws.amazon.com/lake-formation/latest/dg/cross-account-prereqs.html>. DataZone's
  fulfilment conditions, the manage-access role's grantable `DESCRIBE` on the database and grantable
  `DESCRIBE` and `SELECT` on the table, with no version named:
  <https://docs.aws.amazon.com/datazone/latest/userguide/grant-access-to-glue-asset.html>. A project's own
  Glue database needs no added permission to publish from:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/lake-formation-permissions-for-amazon-sagemaker-unified-studio.html>.
  DataZone's publication and grant errors and their fixes:
  <https://docs.aws.amazon.com/datazone/latest/userguide/troubleshooting-datazone.html>.
- The managed blueprints' CloudFormation templates, read 2026-10-19 for Stage 18 decision 1: `get-environment-blueprint` returns `provisioningProperties.cloudFormation.templateUrl`, an S3 access-point URL that answers SigV4 only (a plain fetch returns `InvalidRequest`), read with `s3api get-object` as the infrastructure user in Data Governance: `v2/DataZone-Amazon-SageMaker-ToolingLiteDefault-prod-20260723.template.json` (159,043 bytes) and `v2/DataZone-Amazon-SageMaker-ToolingDefault-prod-20260918.template.json` (245,988 bytes) in the bucket the alias `env-partner-blueprin-7y6few8bfipfncrikgx3ouh18fq66usw2b-s3alias` names. Read 2026-11-21 the same way as the infrastructure user in Sandbox, for [`SMUS.md`](SMUS.md) §Resource blueprints: `v2/DataZone-Amazon-SageMaker-S3Bucket-prod-20250923.template.json` (5,749 bytes).
- Project membership in SageMaker Unified Studio, read 2026-10-20 for Stage 18 step 6.1 and its question iv:
  a member is a Contributor or an Owner, and a member's analytics runs on IAM session credentials the
  service generates for the project's context:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/add-project-members.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/security-authorization.html>.
- What makes an `ON_DEMAND` tool available in a project, read 2026-10-19 for Stage 17 1.5. Updating a project, an admin's blueprint change reaching a project through the owner's *Actions → Update project*: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/update-project.html>. The Generative AI application development profile, whose template enables seven Bedrock blueprints, `AmazonBedrockKnowledgeBase` among them: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/genai-application-development.html>. The DataZone calls on that path: `UpdateProject` (`projectProfileVersion`, `latest` alone) <https://docs.aws.amazon.com/datazone/latest/APIReference/API_UpdateProject.html>, `CreateEnvironment` (`environmentConfigurationId`; `environmentBlueprintIdentifier` documented as V1-only, which the portal sends on this V2 domain without error) <https://docs.aws.amazon.com/datazone/latest/APIReference/API_CreateEnvironment.html>, `PutEnvironmentBlueprintConfiguration` (`enabledRegions` required, minimum 0 items) <https://docs.aws.amazon.com/datazone/latest/APIReference/API_PutEnvironmentBlueprintConfiguration.html> and `ListEnvironmentBlueprintConfigurations` (no account filter) <https://docs.aws.amazon.com/datazone/latest/APIReference/API_ListEnvironmentBlueprintConfigurations.html>.
- The portal's JavaScript, read 2026-10-19 for Stage 17 1.5, downloaded from its public CDN and never run; each path changes with a portal release. The main bundle, whose MLflow entries resolve the blueprint from the domain account's configurations: <https://a.b.cdn.console.awsstatic.com/a/v1/WEM6FZF2DHQXD46KL5UJ4ENIRJAVORMDCSYVJVKZIIQ3VJQMLLXA/index.js>. The Bedrock module, which opens the Generative AI menu only with all seven Bedrock types in the profile: <https://a.b.cdn.console.awsstatic.com/a/v1/RLDNULH5G2X4O5BRWMHN7HKFEWSA3P4EGBV33RMSSWWVVU6UT5HQ/assets/App-D6IrICgA.js>.
- The knowledge base's promotion and the menu it opens, read 2026-10-19 for Stage 17 7.0a and 7.2. The key permissions a provisioned resource needs, one policy for the Tooling blueprint naming no knowledge-base, OpenSearch Serverless or S3 Vectors statement: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/sagemaker-unified-studio-provisioned-resources-key-permissions.html>. The console's two model roles, the provisioning role that creates the inference profile a project needs to reach a model: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/AmazonDataZoneBedrockModelManagementRole.html>; the consumption role a model needs in the playground: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/AmazonDataZoneBedrockFMConsumptionRole.html>. The DataZone console's bundle, downloaded from its public CDN and never run, whose *Set up generative AI* Submit writes an OpenSearch Serverless encryption policy over `collection/bedrock-ide-*`: `a.b.cdn.console.awsstatic.com/a/v1/TDTEDU4FYQYQUV2Q7YXPJZAE2IFRJHB6CPMAXB2DTWLNL6YLKQAQ/main.js`; the path changes with a console release.
- The key a knowledge base's S3 Vectors store needs, read 2026-11-22 for Stage 17 7.4a after the index was refused (`SUP-410`). S3 Vectors' encryption page, whose key-policy example grants `indexing.s3vectors.amazonaws.com` `kms:Decrypt`, and which says a bucket's and an index's encryption cannot change after creation: <https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-vectors-data-encryption.html>. SMUS's key-permissions page, re-read: ten statements, none for S3 Vectors, a knowledge base or OpenSearch Serverless: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/sagemaker-unified-studio-provisioned-resources-key-permissions.html>. Bedrock's knowledge-base setup page, which names no key policy for an S3 Vectors store: <https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-setup.html>.
- The metadata a knowledge base's S3 Vectors index must leave non-filterable, read 2026-11-22 for Stage 17 7.4a after 18 of 20 documents failed (`SUP-411`). Bedrock's chunking page, which says to add `AMAZON_BEDROCK_TEXT` and `AMAZON_BEDROCK_METADATA` as non-filterable keys when the index is created and advises against hierarchical chunking on S3 Vectors: <https://docs.aws.amazon.com/bedrock/latest/userguide/kb-chunking.html>. The setup page's S3 Vectors tab says the same (cited above). S3 Vectors' limits page, each filterable string value up to 2 KB: <https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-vectors-limitations.html>. Its metadata-filtering page, non-filterable keys configured at the index's creation, and ENHANCED indexes in a bucket created on or after 2026-09-30: <https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-vectors-metadata-filtering.html>. Its page on Bedrock knowledge bases, the metadata limits a high token count with hierarchical chunking can exceed: <https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-vectors-bedrock-kb.html>.
- The names S3 Vectors accepts for a vector bucket, read 2026-12-04 for Stage 17 10.7 after `CreateVectorBucket` refused `awsds-sandbox-app-genai-vectors` as reserved (`SUP-501`). S3 Vectors' naming page, which lists no reserved prefix: <https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-vectors-buckets-naming.html>. S3 Tables' naming page, which reserves `xn--`, `sthree-`, `amzn-s3-demo-` and `aws`: <https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-tables-buckets-naming.html>.
- The key a guardrail's creator needs, read 2026-11-22 for Stage 17 7.4 after the IDE's guardrail was refused (`SUP-417`). Bedrock's guardrail encryption page, whose `PermissionsForGuardrailsCreators` grants `kms:Decrypt`, `kms:GenerateDataKey`, `kms:DescribeKey` and `kms:CreateGrant` with no condition, and for its users `kms:Decrypt`: <https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-permissions-kms.html>. Its permissions page, re-read (cited below): <https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-permissions.html>.
- What the Bedrock IDE's guardrail and evaluation forms offer, read 2026-11-22 for Stage 17 7.4 through a page-reading agent (`SUP-418`, `SUP-419`). SMUS's guardrail pages, *"A guardrail consists of the following policies"*, content filters (Hate, Insults, Sexual, Violence) and up to five denied topics, silent on word filters, sensitive information and contextual grounding, with blocked messaging for prompts and responses: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/guardrails.html>, and the component's create page in its Markdown form: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/creating-a-guardrail-component.md>. The evaluation pages, re-read (cited below): a custom dataset *"for each metric you select"*, `referenceResponse` required for question-and-answer prompts and for accuracy and robustness, and *"You can change Max tokens, temperature, and Top P inference parameters"*. The question-and-answer task page, which names a Cohere toxicity issue as its only model restriction: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/model-evaluation-tasks-question-answer.md>.
- What the Bedrock IDE's flow app does on *Save* and on a test, and whether it shares, read 2026-11-22 for Stage 17 7.4b through a page-reading agent (`SUP-448`, `SUP-426`). SMUS's flow app pages, where *Save* saves the app and the run button tests it, and a knowledge base node takes a knowledge base, a response model and an optional guardrail: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/create-flows-app.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/build-flow.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/add-kb-component-prompt-flow-app.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/nodes.html>; its share page, for chat agent apps alone: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/app-share.html>. CloudTrail's record contents, where an event AWS originates through a service's VPC usually carries `AWS Internal` or the service name in `vpcEndpointId` and `vpcEndpointAccountId`: <https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-record-contents.html>; Bedrock's CloudTrail page, where `InvokeFlow`, `Retrieve` and `RetrieveAndGenerate` are data events (`AWS::Bedrock::FlowAlias`, `AWS::Bedrock::KnowledgeBase`) and `InvokeModel` and `Converse` management events: <https://docs.aws.amazon.com/bedrock/latest/userguide/logging-using-cloudtrail.html>.
- SageMaker's Service Reference v1.5, re-read 2026-11-24 for Stage 17 pass 6's simulation: HyperPod's actions on the `cluster` type (`CreateCluster` with `sagemaker:InstanceTypes` and the VPC keys, `DescribeCluster`, `UpdateCluster`, `DeleteCluster`), Partner AI apps' on `partner-app` (`CreatePartnerApp`, `CreatePartnerAppPresignedUrl`, `CallPartnerAppApi`) and Feature Store's on `feature-group` (`CreateFeatureGroup` with the `sagemaker:FeatureGroup*` keys, `PutRecord`, `GetRecord`, `BatchGetRecord`, `BatchWriteRecord`, `DeleteRecord`), and `ListClusters`, `ListPartnerApps` and `ListFeatureGroups` with no resource type: <https://servicereference.us-east-1.amazonaws.com/v1/sagemaker/sagemaker.json>.
- The creates that carry a network configuration outside `DenySageMakerJobsOffVpc`, read 2026-11-24 for Stage 11 7.7, the pages through a page-reading agent (`TM-39`).
  - SageMaker's Service Reference v1.5, re-read: <https://servicereference.us-east-1.amazonaws.com/v1/sagemaker/sagemaker.json>. `sagemaker:VpcSubnets` is on nine of the fourteen creates. `CreateEndpointConfig` is among them, with `sagemaker:VpcSecurityGroupIds` and `sagemaker:NetworkIsolation`, keys the reading of 2026-10-16 did not find. No VPC key is on `CreateAIBenchmarkJob`, `CreateCompilationJob`, `CreateInferenceRecommendationsJob`, `CreateLabelingJob` or `CreateOptimizationJob`.
  - `CreateEndpointConfig`'s API reference ties its `VpcConfig`, `ExecutionRoleArn` and `EnableNetworkIsolation` to no kind of endpoint, and never names an inference component: <https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_CreateEndpointConfig.html>.
  - The inference component's specification and its container's specification: `Container` and `ModelName` are both optional, the image is an ECR path, and neither page names the container's role or network. <https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_InferenceComponentSpecification.html>, <https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_InferenceComponentContainerSpecification.html>.
  - Hosting in a VPC covers `CreateModel`'s `VpcConfig` alone: <https://docs.aws.amazon.com/sagemaker/latest/dg/host-vpc.html>.
  - Network isolation was re-read: a container is internet-enabled by default (cited below).
  - The recommender's input configuration is silent on the network its endpoints take without a `VpcConfig` or with a model name: <https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_RecommendationJobInputConfig.html>.
- Whether a model package group holding versions can be deleted, read 2026-11-23 for Stage 17 9.11 (lxiv) through a page-reading agent. The Studio page for deleting a model group, *"You can only delete an empty model group"*, with no API error named: <https://docs.aws.amazon.com/sagemaker/latest/dg/model-registry-delete-model-group.html>. The `DeleteModelPackageGroup` API reference, which names only a generic `ConflictException`: <https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_DeleteModelPackageGroup.html>. The AWS provider's delete function, which calls `DeleteModelPackageGroup` alone, deletes no version first, and reads a `ValidationException` saying *"does not exist"* as deleted: <https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/internal/service/sagemaker/model_package_group.go>.
- The tag a model package version takes, read 2026-11-22 for Stage 17 3.2 after a version naming `Tags` was refused (`SUP-409`). SageMaker's `CreateModelPackage` API reference, whose `Tags` parameter says a package created in a group uses the group's tags and *"you cannot supply a tag argument"* <https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_CreateModelPackage.html>.
- How a model reaches a SageMaker Unified Studio project, read 2026-10-19 for Stage 17 decision 13. The two model roles' managed policies, in the reference and in the admin guide: <https://docs.aws.amazon.com/aws-managed-policy/latest/reference/AmazonDataZoneBedrockModelManagementPolicy.html>, <https://docs.aws.amazon.com/aws-managed-policy/latest/reference/AmazonDataZoneBedrockModelConsumptionPolicy.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/security-iam-awsmanpol-AmazonDataZoneBedrockModelManagementPolicy.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/security-iam-awsmanpol-AmazonDataZoneBedrockModelConsumptionPolicy.html>. Enabling models for projects and playgrounds in the *Amazon Bedrock models* tab, and the governance project an associated account's identity must join before it publishes models: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/amazon-bedrock.html>. The user guide's Bedrock page, where the administrator decides which models a user reaches: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/bedrock.html>. The foundation model required in each Region beside an inference profile, and `bedrock:InferenceProfileArn`: <https://docs.aws.amazon.com/bedrock/latest/userguide/inference-profiles-prereq.html>. AWS's post of 2025-07-09 narrowing the provisioning role to chosen models: <https://aws.amazon.com/blogs/machine-learning/configure-fine-grained-access-to-amazon-bedrock-models-using-amazon-sagemaker-unified-studio>. The portal's model handler, downloaded from its public CDN and never run, whose project subscribes to a model's listing on first use: <https://a.b.cdn.console.awsstatic.com/a/v1/RLDNULH5G2X4O5BRWMHN7HKFEWSA3P4EGBV33RMSSWWVVU6UT5HQ/assets/module-GY0Cw3hN.js>. The environment resource at the pinned `awscc` 1.98.0, with `environment_role_arn`: <https://raw.githubusercontent.com/hashicorp/terraform-provider-awscc/v1.98.0/docs/resources/datazone_environment.md>; the same provider's documentation tree, which holds no asset, listing or subscription resource: <https://github.com/hashicorp/terraform-provider-awscc/tree/v1.98.0/docs/resources>.

- **SageMaker Unified Studio Git connections, cross-account Git, the release notes, and CodeConnections' GitLab self-managed host and connection sharing** — read 2026-10-25 for INT-13 (Stage 7 7.2), after the user read Production's host form listing its VPCs:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/git-connections.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/cross-account-git.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/release-notes.html> (2026-07-30),
  <https://docs.aws.amazon.com/dtconsole/latest/userguide/connections-create-gitlab-managed.html>,
  <https://docs.aws.amazon.com/dtconsole/latest/userguide/connections-share.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/working-with-repositories.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/performing-git-operations.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/storage.html>. A host with a VPC
  configuration in the GitLab's account, a connection authorized by one GitLab user, the connection shared by
  RAM and enabled for every domain of the receiving account: the path INT-13's row now carries, with its cost.
- **SageMaker Unified Studio's October 2026 releases** — read 2026-10-30 for
  [`upstream-releases.md`](plan/upstream-releases.md), after the user saw RStudio, a deletable default space and an
  assistant in the portal. The release notes, 2026-10-08 to 2026-10-29 (the `SageMakerAIDomain` blueprint, RStudio,
  the redesigned catalog, the Spark History Server, light mode, custom designations):
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/release-notes.html>; the blueprint's
  parameters and RStudio's inline policy:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/sagemaker-ai-domain.html>; RStudio
  spaces: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/rstudio.html>; the licence, from
  Posit or AWS Marketplace, granted through License Manager in `us-east-1`:
  <https://docs.aws.amazon.com/sagemaker/latest/dg/rstudio-license.html>; License Manager at no charge:
  <https://aws.amazon.com/license-manager/pricing/>; the code spaces page, still saying the default JupyterLab
  space cannot be deleted: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/code-spaces-idc.html>;
  the generative AI assistance page, Amazon Q and the Data Agent, unchanged:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/amazonq.html>; the document history's
  policy entries of 2026-10-27 and 2026-10-29:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/doc-history.html>; the designations
  link, answering page-not-found on 2026-10-30:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/designations.html>; botocore's
  changelog, 1.43.115 to 1.43.122, and the DataZone model the designation calls ran on:
  <https://github.com/boto/botocore/blob/develop/CHANGELOG.rst>,
  <https://github.com/boto/botocore/blob/develop/botocore/data/datazone/2018-05-10/service-2.json>; What's New,
  light mode, the Glue catalog's OAuth and MLflow 3.16:
  <https://aws.amazon.com/about-aws/whats-new/2026/10/smus-light-mode>,
  <https://aws.amazon.com/about-aws/whats-new/2026/10/glue-catalog-oauth-iceberg-rest/>,
  <https://aws.amazon.com/about-aws/whats-new/2026/10/mflow-version-3-16/>. The blueprint's page read again
  2026-11-18 for `SUP-379`: its sections are the profile's deployment settings, the parameters and RStudio's
  inline policy, and it names no S3 path, prefix or `ProjectS3Path`.
- **SageMaker Unified Studio's releases to 2026-11-12** — read 2026-11-13 for
  [`upstream-releases.md`](plan/upstream-releases.md). The release notes' November entries, layout customization
  for designations, the Glue Studio job migration tool, notifications for scheduled runs and the two Workday
  connections: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/release-notes.html>; the
  designations pages, which now answer: a custom designation as a selection from a fixed permission set in six
  categories, the DataAgent actions required in each, data sources left to IAM, and the RAM permission versions
  an associated account needs:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/designations.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/designation-permissions.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/example-designations.html>; the
  migration tool's page: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/job-migration.html>;
  the admin guide's document history, with the domain execution policy's entries of 2026-11-05 and 2026-11-12
  and, read again at 02:48 UTC on 2026-11-14, the two project policies' entries of 2026-11-13:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/doc-history.html>; AWS's managed
  policy reference, which gives each policy's version and edit time (v76, v47, v84 and v9 on the pages, v27 for
  the domain execution policy; IAM listed v77, v48 and v85 that evening, `SUP-005`):
  <https://docs.aws.amazon.com/aws-managed-policy/latest/reference/SageMakerStudioProjectUserRolePolicy.html>,
  <https://docs.aws.amazon.com/aws-managed-policy/latest/reference/SageMakerStudioProjectRoleMachineLearningPolicy.html>,
  <https://docs.aws.amazon.com/aws-managed-policy/latest/reference/SageMakerStudioProjectProvisioningRolePolicy.html>,
  <https://docs.aws.amazon.com/aws-managed-policy/latest/reference/SageMakerStudioBedrockKnowledgeBaseServiceRolePolicy.html>,
  <https://docs.aws.amazon.com/aws-managed-policy/latest/reference/SageMakerStudioDomainExecutionRolePolicy.html>;
  What's New, the Workday integration and the console assistant's new name:
  <https://aws.amazon.com/about-aws/whats-new/2026/11/aws-analytics-workday-data-cloud/>,
  <https://aws.amazon.com/about-aws/whats-new/2026/11/q-developer-renamed-aws-assistant/>.
- **SageMaker Unified Studio's resource blueprints** — read 2026-11-20 for
  [`upstream-releases.md`](plan/upstream-releases.md) and [`SMUS.md`](SMUS.md) §Resource blueprints, after the
  user saw a project's *Resource blueprints* page. The release note of 2026-11-20, and the 2026-11-17 entry on
  asset ownership transfer: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/release-notes.html>;
  What's New of the same day, found through the directory API:
  <https://aws.amazon.com/about-aws/whats-new/2026/11/amazon-sagemaker-adds-new-capabilities/>; the admin guide's
  overview, the three controls and the two project kinds:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/resource-blueprints.html>; the
  provisioning role, a blueprint's own before the account's, the project execution role last:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/resource-blueprint-provisioning-role.html>;
  the grants, a designation and a domain unit, at most 20:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/grant-deploy-resource-blueprints.html>;
  the *Default Project Profile* and `DISASSOCIATE`:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/remove-project-profile.html>; the
  blueprints each project kind deploys:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/available-resource-blueprints.html>;
  the console's *Authorization* tab and the *Manage Environments* requirement:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/authorization-for-blueprints.html>;
  the exports a custom Tooling blueprint owes the managed ones:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/tooling-managed-compatibility.html>;
  the *Manage environments* permission's actions:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/designation-permissions.html>; the user
  guide's page, *Blueprint deployments* and *Deploy*:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/deploying-resources.html>. botocore
  1.44.8's changelog entry, its PyPI upload time and its DataZone model, compared with 1.44.2's:
  <https://github.com/boto/botocore/blob/develop/CHANGELOG.rst>, <https://pypi.org/pypi/botocore/1.44.8/json>,
  <https://github.com/boto/botocore/blob/1.44.8/botocore/data/datazone/2018-05-10/service-2.json>.
- Code spaces, and an environment's deployment record — the user-guide page that routes IAM and Identity Center domains to their own code-spaces pages, and the DataZone API's `GetEnvironment` and `EnvironmentDeploymentDetails`, which define `VALIDATION_FAILED`, `FAILED_VALIDATION` and the `failureReason` an environment carries (6d 2.6 item 3, the `[]` read 2026-10-30): <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/ide-spaces.html>, <https://docs.aws.amazon.com/datazone/latest/APIReference/API_GetEnvironment.html> and <https://docs.aws.amazon.com/datazone/latest/APIReference/API_EnvironmentDeploymentDetails.html>.
- **RStudio on SageMaker AI, the pages 6d 2.6 item 5 rests on** — read 2026-10-31 before the user's licence and
  policy acts. The licence, granted in `us-east-1` and accepted in the domain's Region after the console's
  first-time onboarding: <https://docs.aws.amazon.com/sagemaker/latest/dg/rstudio-license.html>; the network
  page, a VPC-only domain needing interface endpoints for `sagemaker.api` and License Manager and an EFS:
  <https://docs.aws.amazon.com/sagemaker/latest/dg/rstudio-network.html>; the CLI page, the RStudioServerPro
  app's licence call from the subnet and the service-managed groups:
  <https://docs.aws.amazon.com/sagemaker/latest/dg/rstudio-create-cli.html>; adding RStudio to a living domain,
  every app deleted first and `AccessStatus` `DISABLED` on existing profiles:
  <https://docs.aws.amazon.com/sagemaker/latest/dg/rstudio-add-existing.html>; EFS creation after a domain's
  birth (`HomeEFSCreation`, off by default for quick-setup domains since 2026-06-01):
  <https://docs.aws.amazon.com/sagemaker/latest/dg/studio-updated-automount.html>; the management index:
  <https://docs.aws.amazon.com/sagemaker/latest/dg/rstudio-manage.html>; the concepts page, the `domain-shared`
  server app, RSession and RSessionGateway: <https://docs.aws.amazon.com/sagemaker/latest/dg/rstudio.html>;
  the RStudio space in the portal: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/rstudio.html>.
- **The `SageMakerAIDomain` pilot's admin pages, and Kiro CLI** — read 2026-10-30 for 6d decision 15 and step
  10. Enabling a blueprint from the console's *Blueprints* tab:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/enable-disable-blueprints.html>; a
  blueprint's deployment settings in a profile, with the Editable box:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/add-blueprint-deployment-settings.html>;
  its authorization by domain unit:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/authorization-for-blueprints.html>;
  the managed blueprints' dependence on the Tooling environment's exports:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/tooling-managed-compatibility.html>;
  the Tooling parameters (`enableSpaces` among them):
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/manage-tooling-blueprint.html>; the
  supported-blueprints table, with the new row:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/supported-blueprints.html>; the KMS
  statements a customer key needs, none new for this blueprint:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/sagemaker-unified-studio-provisioned-resources-key-permissions.html>.
  Kiro CLI in a JupyterLab space, pre-installed, Builder ID or Identity Center, *"test network access from
  your browser, not from the space"*:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/q-actions.html>; Kiro the IDE against
  a space: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/kiro-for-smus.html>; Kiro's
  login methods and the device flow: <https://kiro.dev/docs/getting-started/authentication/>; the community's
  reading of *dispatch failure* as the HTTP client failing to send, behind a proxy or without a route:
  <https://gist.github.com/Chen188/e7d1023c92efb84fa35f72a33a1d14ed>.

- **The AI/ML and Generative AI menus of SageMaker Unified Studio, read again (2026-11-16, for
  [Stage 17](plan/stages/stage-17-sandbox-machine-learning.md)'s passes 9 and 10 and
  [`runbooks/sagemaker-ai-ml.md`](plan/runbooks/sagemaker-ai-ml.md)).** Each page was read in its
  Markdown form, the URL below with `.md` in place of `.html`, through a page-reading agent, unless the
  HTML form is named; the stage log's entries of that day hold each sentence quoted.
  - The user guide's table of contents: *AI and machine learning* holds *Amazon Bedrock in SageMaker
    Unified Studio* and *Machine learning*, the second in two chapters, one for Identity Center-based
    domains (JumpStart models, JupyterLab, training, inference endpoints, pipelines, the model registry,
    MLflow, HyperPod clusters, Partner AI apps) and one for IAM-based domains (foundation models
    discovered and deployed, MLflow, custom training jobs, registered models, Feature Store). The
    chapter's opening page says nothing on which domain type offers which capability:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/toc-contents.json>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/sagemaker.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/sagemaker-identity-center-based-domains.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/sagemaker-iam-based-domains.html>.
  - The Identity Center chapter, whose navigation is **AI/ML** and then *JumpStart models*, *Inference
    endpoints*, *ML pipelines*, *Model registry* and *MLflow*. A pipeline is defined in the visual
    designer or by a definition JSON, imported from a file and downloaded as one, the page stating
    nothing on a schedule, a workflow or another account; *"For each run of the ML pipeline, create a
    model version that you register in the model group you created in the first step."*; *"MLflow Apps
    are the latest offering with faster startup times and cross-account sharing"*:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/sagemaker-discover-models.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/sagemaker-build-models.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/sagemaker-train-models.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/sagemaker-deploy-models.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/sagemaker-pipelines.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/sagemaker-register-models.xml.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/sagemaker-experiments.xml.html>.
  - Outside the two chapters: the common use case *Train and deploy an XGBoost model*, which asks for a
    project of the **All capabilities** profile with an MLflow tracking server, whose endpoint *"runs on
    a dedicated `ml.m5.large` instance and incurs costs as long as it is in service"* and whose training
    is followed under **AI/ML**, *Training jobs*; and the tutorial *Train an ML model*, a sample
    notebook, *Customer Churn Prediction*, that saves `churn_prediction_model.pkl`:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/sagemaker-xgboost-recipe.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/gs-ml.html>.
  - The IAM chapter, whose navigation is **Models** with the tabs *Foundation Models* and *Registered
    Models*, **Training Jobs** and **Feature Store**: *"Note that you can't create a new MLflow App in
    Amazon SageMaker Unified Studio."*; *"The Feature Store interface described on this page is
    available in Amazon SageMaker Unified Studio domains configured with AWS IAM."*, with the SDK *"in
    any domain type"*; *"You cannot edit or delete features after the feature group is saved."*:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/discover-foundation-models.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/deploy-foundation-models.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/use-mlflow-experiments.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/create-monitor-training-jobs.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/manage-registered-models.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/feature-store.html>.
  - The release notes, entry of October 8, 2026: the chat playground, the image and video playground and
    the shared apps and prompts are under **Playground**, and chat agent, flow, prompt and my apps under
    **AI apps**:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/release-notes.html>.
  - Amazon Bedrock in SageMaker Unified Studio: two kinds of app, a chat agent app and a flow app; a
    playground that *"doesn't support Provisioned throughput, custom models or imported models"*; a chat
    agent app deployed by an alias and a version, eight aliases at most; a shared app published to the
    catalog, whose snapshot stops being shared only with the app's deletion; an evaluation with no
    human-based form, the Bedrock API listing every evaluation job *"in the AWS account that hosts the
    project"*:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/bedrock.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/bedrock-playgrounds.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/model-catalog.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/create-chat-app.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/create-flows-app.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/app-share.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/app-deploy.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/evaluation.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/prompt-mgmt.html>.
  - The export of an app: a zip of CloudFormation templates, `amazon-bedrock-ide-app-export-*.zip`,
    deployed *"into your AWS account (or another AWS account, if you prefer)"* by a shell script over
    the AWS CLI, with a role that carries `provisioning-inline-policy.json`, an S3 bucket and,
    optionally, a KMS key tagged `EnableBedrock` `true`; a knowledge base's data source files and a
    function's secrets are not exported; an app is saved and run before it is exported. The overview
    names the script `deploy-app.sh` and the deployment page `deployApp.sh`:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/app-export.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/app-export-chat-app.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/app-deploy-app.html>.
  - Not read, each a client error in the Markdown form and a page with no body in the HTML form: *Create
    a chat agent app with Amazon Bedrock* and the user guide's document history:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/create-chat-agent-app.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/doc-history.html>.
  - The administrator guide's document history, whose two forms differ. The HTML form holds entries of
    October 29, 2026: `SageMakerStudioProjectRoleMachineLearningPolicy` gained *"Amazon Bedrock
    AgentCore permissions, most of which are limited to resources tagged with the user's project"*, and
    `SageMakerStudioProjectUserRolePolicy` the passing of roles to AgentCore and the logs of its
    runtimes. The Markdown form stops at June 29, 2026:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/doc-history.html>.

- **The evaluations of Amazon Bedrock in SageMaker Unified Studio and Amazon Bedrock's prompt datasets
  (read 2026-11-19, for [Stage 17](plan/stages/stage-17-sandbox-machine-learning.md)'s step 7.4).** Each
  page was read in its HTML form through a page-reading agent.
  - The IDE's evaluations are automatic alone: *"Amazon Bedrock in SageMaker Unified Studio doesn't
    support Human-based evaluations."*, and no page names a judge model. The metrics are Toxicity,
    Accuracy and Robustness; the tasks General text generation, Text summarization, Question and answer
    and Text classification; a job takes up to 1000 prompts. The form's *Upload a dataset to S3* puts the
    file in a bucket the IDE manages, whose location the project's **Data Store** shows, and *Choose a
    dataset from S3* picks one already uploaded. A custom dataset is JSON lines, each line a `prompt`, a
    `referenceResponse` (required for question and answer, and for accuracy and robustness) and an
    optional `category`:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/evaluation.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/model-evaluation-jobs-management-create.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/model-evaluation-prompt-datasets.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/model-evaluation-prompt-datasets-custom.html>.
  - Amazon Bedrock's own pages give an automatic job the same keys and a judge job an optional
    `referenceResponse`. The judge models include Claude Haiku 4.5
    (`anthropic.claude-haiku-4-5-20251001-v1:0`) and Nova 2 Lite, and not Nova Lite v1:
    <https://docs.aws.amazon.com/bedrock/latest/userguide/model-evaluation-prompt-datasets.html>,
    <https://docs.aws.amazon.com/bedrock/latest/userguide/model-evaluation-prompt-datasets-judge.html>,
    <https://docs.aws.amazon.com/bedrock/latest/userguide/evaluation-judge.html>.
    Not read, a page holding its title alone:
    <https://docs.aws.amazon.com/bedrock/latest/userguide/model-evaluation-prompt-datasets-custom.html>.

- **MLflow's release notes from 3.16.0 to 3.17.2 (read 2026-11-19, for
  [Stage 17](plan/stages/stage-17-sandbox-machine-learning.md)'s step 0.3 and
  [`examples/sandbox-ml/`](../examples/sandbox-ml/README.md)).** GitHub's release pages, through a
  page-reading agent; 3.16.0 and 3.17.0 read to about 60% of the page, the others whole, and v3.16.2 a
  404. No release from 3.16.1 to 3.17.2 removes or deprecates a call the scripts make;
  `mlflow.xgboost.log_model`'s positional `artifact_path` is in no note, and the signatures were read from
  both versions installed:
  <https://github.com/mlflow/mlflow/releases/tag/v3.16.0>,
  <https://github.com/mlflow/mlflow/releases/tag/v3.16.1>,
  <https://github.com/mlflow/mlflow/releases/tag/v3.17.0>,
  <https://github.com/mlflow/mlflow/releases/tag/v3.17.1>,
  <https://github.com/mlflow/mlflow/releases/tag/v3.17.2>.

- **SageMaker AI's developer guide on Feature Store, MLflow and a container's network isolation, its
  pricing page, and the XGBoost container's code (read 2026-11-16 and 2026-11-17, for
  [Stage 17](plan/stages/stage-17-sandbox-machine-learning.md) decisions 17, 20 and 21 and step 6.4).**
  The guide's pages in their Markdown form.
  - Feature Store: *"Create feature groups that can be configured to include an online or offline store,
    or both."*; the offline store is Parquet in S3, and *"When you call `PutRecord`, your data is
    buffered, batched, and written into Amazon S3 within 15 minutes."*; *"For batch ingestion, you can
    configure a processing job to batch ingest your data into Feature Store"*; the managed policy
    `AmazonSageMakerFeatureStoreAccess`; *"After they are created, feature groups are mutable and can
    evolve their schema after creation."*, beside the portal page's sentence that a saved feature is
    never edited or deleted:
    <https://docs.aws.amazon.com/sagemaker/latest/dg/feature-store.html>,
    <https://docs.aws.amazon.com/sagemaker/latest/dg/feature-store-concepts.html>,
    <https://docs.aws.amazon.com/sagemaker/latest/dg/feature-store-ingest-data.html>,
    <https://docs.aws.amazon.com/sagemaker/latest/dg/feature-store-adding-policies.html>,
    <https://docs.aws.amazon.com/sagemaker/latest/dg/feature-store-offline.html>.
  - MLflow: MLflow Apps are available in US West (Oregon), and *"All MLflow REST APIs are represented as
    IAM actions under the `sagemaker-mlflow` service prefix."*:
    <https://docs.aws.amazon.com/sagemaker/latest/dg/mlflow.html>.
    Not read, a client error: <https://docs.aws.amazon.com/sagemaker/latest/dg/mlflow-app.html>. The
    pricing page: *"Customers pay for MLflow Tracking Servers based on compute and storage costs."*, and
    no sentence on what an MLflow App bills:
    <https://aws.amazon.com/sagemaker/ai/pricing/>.
  - Network isolation: *"When you enable network isolation, your training and inference containers can't
    make any outbound network calls to any service, including Amazon S3."*; *"No AWS credentials are
    made available to the container runtime environment."*; *"SageMaker AI still handles all necessary
    Amazon S3 download and upload operations using your SageMaker AI execution role."*:
    <https://docs.aws.amazon.com/sagemaker/latest/dg/mkt-algo-model-internet-free.html>.
  - The XGBoost container's `serve_utils.py`, at `master`: `get_loaded_booster` tries `pkl.load` on the
    model file first and `Booster.load_model` after it, so a served archive is unpickled. The copy
    inside the `3.0-5` image was not read:
    <https://raw.githubusercontent.com/aws/sagemaker-xgboost-container/master/src/sagemaker_xgboost_container/algorithm_mode/serve_utils.py>.

- **MLflow beside the portal's graph tools (read 2026-11-21, for
  [`SMUS-GRAPH-TOOLS.md`](SMUS-GRAPH-TOOLS.md)).** Through page-reading agents, in the pages' Markdown form.
  - The ML pipelines visual editor's MLflow integration: *Integration → MLflow* on the toolbar picks a
    tracking server or an app and an experiment for the pipeline's metrics, *Update app and experiment*
    overrides both for one execution, and a default MLflow application is created when the editor is
    entered. The page names no Studio, no domain type and no writer of the run:
    <https://docs.aws.amazon.com/sagemaker/latest/dg/build-and-manage-steps-integration.html>.
  - The automatic registration of an MLflow model in the SageMaker Model Registry, an opt-in sync turned on
    with `UpdateMlflowApp` or `UpdateMlflowTrackingServer`: `mlflow.register_model()` creates a model
    package group named `<registered model>-<suffix>`, the suffix the first six characters of a SHA-256 of
    the ARN's last segment, and a version in it, whose approval is a separate SageMaker call:
    <https://docs.aws.amazon.com/sagemaker/latest/dg/mlflow-track-experiments-model-registration.html>.
  - Logging through the MLflow SDK with the server's ARN as the tracking URI, the page silent on where the
    code runs: <https://docs.aws.amazon.com/sagemaker/latest/dg/mlflow-track-experiments-log-metrics.html>.
    The overview, re-read, names no default app for an account or a domain:
    <https://docs.aws.amazon.com/sagemaker/latest/dg/mlflow.html>.
  - `CreateTrainingJob`'s `MlflowConfig`, an MLflow resource's ARN, an experiment and a run name, with no
    sentence on who writes the run or on network isolation:
    <https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_CreateTrainingJob.html>,
    <https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_MlflowConfig.html>.
  - The user guide's MLflow pages, re-read: the UI opens on experiments, models and traces; one page creates
    an app from *Compute → MLflow* and the other connects one by its ARN; none joins MLflow to ML
    pipelines, workflows, Visual ETL or lineage, and the release notes hold no MLflow entry:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/use-mlflow-experiments.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/sagemaker-experiments.xml.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/sagemaker-iam-based-domains.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/release-notes.html>.
  - MLflow's tracking pages: a run records one execution of code, an experiment groups runs and models, the
    UI lists, searches and compares runs and charts their metrics, and a child run carries
    `mlflow.parentRunId`: <https://mlflow.org/docs/latest/ml/tracking/>,
    <https://mlflow.org/docs/latest/ml/tracking/tracking-api/>. The trace view, a span tree with each span's
    latency on a timeline and the run a trace was logged in:
    <https://mlflow.org/docs/latest/genai/tracing/observe-with-traces/ui>. The 3.16.0 highlights, a rebuilt
    trace explorer, span links and trace views the assistant builds: <https://mlflow.org/releases/3.16.0/>.
    Tried for whether MLflow 3 removed MLflow Recipes, and returned no text:
    <https://mlflow.org/docs/latest/genai/mlflow-3/breaking-changes/>,
    <https://github.com/mlflow/mlflow/releases/tag/v3.0.0>.

- **Amazon Bedrock for an application's model call: Agents Classic, a guardrail enforced in IAM and at
  the account, inference profiles and the models of `us-west-2` (read 2026-11-16 and 2026-11-17, for
  [Stage 17](plan/stages/stage-17-sandbox-machine-learning.md) pass 10 and its decisions 22 to 27).**
  The pages in their Markdown form unless the HTML form is named.
  - Agents Classic's maintenance mode: *"Amazon Bedrock Agents (launched November 2023) is now Amazon
    Bedrock Agents Classic and will no longer be open to new customers starting on July 30, 2026."*;
    *"Only CreateAgent and InvokeInlineAgent are restricted for accounts without prior usage."*, which
    receive an `AccessDeniedException`; *"There is no exception process."*; *"We recommend that you
    migrate your Amazon Bedrock Agents Classic workloads to Amazon Bedrock AgentCore."*; *"Knowledge
    Bases continue to work and are not affected by maintenance mode."* The page states nothing on Amazon
    Bedrock Flows or on prompt management:
    <https://docs.aws.amazon.com/bedrock/latest/userguide/agents-classic-maintenance-mode.html>.
  - A guardrail enforced in IAM (HTML form): *"You can enforce the use of a specific guardrail for model
    inference by including the `bedrock:GuardrailIdentifier` condition key in your IAM policy."*, for
    `Converse`, `ConverseStream`, `InvokeModel` and `InvokeModelWithResponseStream`; the example for any
    numbered version of one guardrail compares with `ArnLike` and a `:*` suffix; the limits are a role
    that also calls `RetrieveAndGenerate`, `InvokeAgent` or `InvokeInlineAgent`, and the guardrail input
    tags, which leave a prompt unassessed while *"the guardrail is always applied on the response"*:
    <https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-permissions-id.html>.
  - Guardrail permissions: `bedrock:ApplyGuardrail` to use one, and `CreateGuardrail`,
    `CreateGuardrailVersion`, `DeleteGuardrail`, `GetGuardrail`, `ListGuardrails` and `UpdateGuardrail`
    to manage one. Cross-Region guardrail inference is a guardrail profile's, a system-defined resource,
    `us.guardrail.v1:0` routing a guardrail of `us-west-2` to `us-east-1`, `us-east-2` and `us-west-2`:
    <https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-permissions.html>,
    <https://docs.aws.amazon.com/bedrock/latest/userguide/guardrail-profiles-permissions.html>,
    <https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-cross-region.html>,
    <https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-cross-region-support.html>.
  - Enforced guardrails: *"Account-level enforcement – Designate a particular version of a guardrail
    within an AWS account for all Amazon Bedrock model invocations from that account."*; where a request
    names a guardrail too, *"The net effect is a union of all guardrails, with the most restrictive
    control taking precedence."*; *"Charges apply to each enforced guardrail according to its configured
    safeguards"*; the organization's form is an Organizations policy of the type `BEDROCK_POLICY`. The
    page names no IAM action for the configuration and no agent, knowledge base, flow or AgentCore, and
    two other names tried for it returned a client error:
    <https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-enforcements.html>,
    <https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html>,
    <https://docs.aws.amazon.com/bedrock/latest/APIReference/API_PutEnforcedGuardrailConfiguration.html>,
    <https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_bedrock.html>.
  - Application inference profiles (the first in its HTML form): *"To create an application inference
    profile for one Region, specify a foundation model. Usage and costs for requests made to that Region
    with that model will be tracked."*; a profile is created over a foundation model where the model
    supports on-demand inference in the Region, or over a cross-Region inference profile where the model
    is served only through one:
    <https://docs.aws.amazon.com/bedrock/latest/userguide/inference-profiles-create.html>,
    <https://docs.aws.amazon.com/bedrock/latest/userguide/inference-profiles-support.html>.
  - The models by Region: one table for each model and one row for each Region, with the columns
    In-Region, Geo and Global, read word for word to the Claude Haiku 5.5 table and no further. In
    `us-west-2`: Amazon Nova Lite In-Region and Geo, Nova Micro Geo alone, Nova Pro Geo alone, Nova 2
    Lite Geo and Global, Titan Text Embeddings V2 In-Region alone. The Nova user guide's Regions cell
    lists no US West (Oregon) for Nova Pro, Nova Lite and Nova Micro but through cross-Region inference,
    so the two pages disagree on Nova Lite:
    <https://docs.aws.amazon.com/bedrock/latest/userguide/models-regions.html> (a stub that points at
    the table),
    <https://docs.aws.amazon.com/bedrock/latest/userguide/models-region-compatibility.html>,
    <https://docs.aws.amazon.com/nova/latest/userguide/what-is-nova.html>.
  - Not read: the service authorization reference for Amazon Bedrock, a page with no body in the HTML
    form and a client error in the Markdown form:
    <https://docs.aws.amazon.com/service-authorization/latest/reference/list_amazonbedrock.html>.

- **Stage 17's preflights and the guardrail's API (read 2026-11-17, for
  [Stage 17](plan/stages/stage-17-sandbox-machine-learning.md) steps 9.1, 10.1 and 10.2).**
  - The Service Reference v1.5, the machine form of the authorization reference: `Converse` is authorized
    as `bedrock:InvokeModel` and `ConverseStream` as `InvokeModelWithResponseStream`, each also listing
    `ApplyGuardrail`, `InvokeTool` and `CallWithBearerToken`; `bedrock:GuardrailIdentifier` is carried by
    the two invokes alone; `ApplyGuardrail` has no action-level condition key; `CreateGuardrail` takes
    `aws:RequestTag/${TagKey}` and `aws:TagKeys` and has no `guardrail` resource; the three
    enforced-configuration calls are authorized as themselves, with no resource type and no condition
    key. For SageMaker, `ListModelPackages` has the resource type `model-package`, `CreateModelPackage`
    and `UpdateModelPackage` take `sagemaker:ModelApprovalStatus`, and the job creates list
    `sagemaker:VolumeKmsKeyArn`:
    <https://servicereference.us-east-1.amazonaws.com/v1/bedrock/bedrock.json>,
    <https://servicereference.us-east-1.amazonaws.com/v1/sagemaker/sagemaker.json>. The HTML form of
    Bedrock's page, its first 100,000 characters, has a body now:
    <https://docs.aws.amazon.com/service-authorization/latest/reference/list_amazonbedrock.html>.
  - The models by Region, the whole page: the `us-west-2` In-Region rows match `ListFoundationModels`;
    some models are In-Region only through `bedrock-mantle`, which `vpc-egress` excludes, Claude Haiku
    4.5, three Gemma 4, GPT-6 Astra, GPT-5.6 Terra and Luna, GPT-5.4, Grok 4.6 and Grok 4.3 among them:
    <https://docs.aws.amazon.com/bedrock/latest/userguide/models-region-compatibility.html>.
  - The guardrail's API: `GetGuardrail`'s `description` is the guardrail's, and `ListGuardrails` and
    `GuardrailSummary` document none per version, so `app-genai` keeps its definition's hash in a tag too;
    a Converse guard block is `{"guardContent":{"text":{"text":…}}}`, and once a request holds one only
    those blocks are assessed; a masking ends with the stop reason `guardrail_intervened`; the Standard tier
    requires cross-Region inference, so a guardrail with no guardrail profile is Classic; prompt attack's
    output strength is `NONE`:
    <https://docs.aws.amazon.com/bedrock/latest/APIReference/API_GetGuardrail.html>,
    <https://docs.aws.amazon.com/bedrock/latest/APIReference/API_ListGuardrails.html>,
    <https://docs.aws.amazon.com/bedrock/latest/APIReference/API_GuardrailSummary.html>,
    <https://docs.aws.amazon.com/bedrock/latest/APIReference/API_runtime_GuardrailConverseContentBlock.html>,
    <https://docs.aws.amazon.com/bedrock/latest/APIReference/API_runtime_GuardrailConverseTextBlock.html>,
    <https://docs.aws.amazon.com/bedrock/latest/APIReference/API_runtime_GuardrailConfiguration.html>,
    <https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-use-converse-api.html>,
    <https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-tiers.html>,
    <https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-sensitive-filters.html>,
    <https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-cross-region.html>,
    <https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-prompt-attack.html>.
  - boto3 1.43.1, the worker's, and its neighbours 1.43.0 and 1.44.4, for `app-genai`'s lock:
    <https://pypi.org/pypi/boto3/1.43.1/json>.

- **Amazon Bedrock AgentCore (read 2026-11-16, its rates 2026-11-17, for
  [Stage 17](plan/stages/stage-17-sandbox-machine-learning.md) decision 26 (a) and step 10.11).** The
  developer guide and the API references in their Markdown form.
  - The service and its Regions: Runtime is *"A secure, serverless runtime environment purpose-built for
    deploying and scaling dynamic AI agents and tools."*, and the harness *"A managed agent loop that
    lets you define and invoke AI agents with a single API call."* US West (Oregon) reads yes for the
    harness, Runtime's microVMs and Instances, Memory, Gateway, Identity, the built-in tools,
    Observability, Policy and Evaluations:
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/what-is-bedrock-agentcore.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agentcore-regions.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/harness.html>.
  - Runtime: *"In AgentCore Runtime, each user session runs in a dedicated microVM with isolated CPU,
    memory, and filesystem resources."*; *"Sessions run for up to 8 hours on microVMs, or up to 14 days
    on Instances."*; direct code deployment takes a zip of Linux arm64 dependencies in S3 (*"AgentCore
    Runtime supports only the **arm64** architecture."*), 250 MB zipped and 750 MB unzipped at most, on
    `PYTHON_3_10` to `PYTHON_3_14` or `NODE_22`:
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agents-tools-runtime.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-get-started-code-deploy.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-get-started-code-deploy-python.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-code-deploy-supported-runtimes.html>.
  - The network: a runtime's `networkMode` is `PUBLIC` or `VPC`, and in VPC mode it *"does not have
    internet access by default"*; US West (Oregon)'s supported zones are `usw2-az1`, `usw2-az2` and
    `usw2-az3`; the network interfaces are the service-linked role
    `AWSServiceRoleForBedrockAgentCoreNetwork`'s, and one *"may persist in your VPC for up to 8 hours
    before it is automatically removed"*; the interface endpoints are `bedrock-agentcore`,
    `bedrock-agentcore-control` and `bedrock-agentcore.gateway`, and they take endpoint policies:
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agentcore-vpc.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/vpc-interface-endpoints.html>.
  - The permissions: an execution role trusted by `bedrock-agentcore.amazonaws.com` under
    `aws:SourceAccount` and `aws:SourceArn`; the caller's managed policy `BedrockAgentCoreFullAccess`,
    which *"grants broad permissions including GetWorkloadAccessTokenForUserId, which allows issuing
    workload access tokens using caller-supplied user identifier strings without IdP token
    verification"*; the page states neither `iam:PassRole` nor the permission to invoke:
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-permissions.html>.
    The service authorization reference (HTML form, read to about 90,000 characters, its condition-key
    and resource-type tables not received): `CreateAgentRuntime` takes the condition keys
    `bedrock-agentcore:subnets` and `bedrock-agentcore:securityGroups` and depends on `iam:PassRole`,
    and no key for the network mode was seen:
    <https://docs.aws.amazon.com/service-authorization/latest/reference/list_amazonbedrockagentcore.html>.
  - The API: `CreateAgentRuntime` and `UpdateAgentRuntime`, with a runtime's artifact (a container or a
    code configuration), its network, protocol, lifecycle and authorizer configurations, and
    `InvokeAgentRuntime`:
    <https://docs.aws.amazon.com/bedrock-agentcore-control/latest/APIReference/API_CreateAgentRuntime.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore-control/latest/APIReference/API_UpdateAgentRuntime.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore-control/latest/APIReference/API_AgentRuntimeArtifact.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore-control/latest/APIReference/API_NetworkConfiguration.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore-control/latest/APIReference/API_ProtocolConfiguration.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore-control/latest/APIReference/API_LifecycleConfiguration.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore-control/latest/APIReference/API_AuthorizerConfiguration.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_InvokeAgentRuntime.html>.
  - The rates. The pricing page, its first 39,942 of 62,199 characters: *"Runtime microVMs v1 CPU
    $0.0895 per vCPU-hour"*, *"v1 Memory $0.00945 per GB-hour"*, *"Billing is calculated per second,
    using actual CPU and memory consumption, with a 1-second minimum"*; it states neither the Region of
    its rates nor what a deployed runtime with no invocation bills:
    <https://aws.amazon.com/bedrock/agentcore/pricing/>.
    The Region's offer file, version `20261113204112`, published `2026-11-13T20:41:12Z`, 922 products,
    read with no credential: the same two rates on Runtime's consumption-based rows, 0.1276 and 0.0169
    USD on the usage types that end in `-v2`, and no row for a runtime that exists with no session
    ([`PRICING.md`](PRICING.md)):
    <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonBedrockAgentCore/current/us-west-2/index.json>.
- **AgentCore's service-linked roles and CloudWatch Transaction Search (read 2026-12-04, for
  [Stage 17](plan/stages/stage-17-sandbox-machine-learning.md) step 10.11).** AWS's pages in their Markdown
  form, read by a subagent with no AWS call.
  - The service-linked roles: `AWSServiceRoleForBedrockAgentCoreNetwork`
    (`network.bedrock-agentcore.amazonaws.com`), created by a runtime, code interpreter or browser with a
    VPC configuration, and `AWSServiceRoleForBedrockAgentCoreRuntimeIdentity`
    (`runtime-identity.bedrock-agentcore.amazonaws.com`), created by any runtime's create or update on or
    after 2025-10-13; each deletable only once the resources that created it are gone. The RuntimeIdentity
    policy allows the three `GetWorkloadAccessToken*` actions, on `*` since its version 2 of 2026-11-19;
    AWS notes that a deny over them uses `Resource: "*"` or `NotResource`:
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/service-linked-roles.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/security-iam-awsmanpol.html>,
    <https://docs.aws.amazon.com/aws-managed-policy/latest/reference/BedrockAgentCoreNetworkServiceRolePolicy.html>,
    <https://docs.aws.amazon.com/aws-managed-policy/latest/reference/BedrockAgentCoreRuntimeIdentityServiceRolePolicy.html>.
  - Turning Transaction Search on: a CloudWatch Logs resource policy letting `xray.amazonaws.com` write
    `aws/spans` and `/aws/application-signals/data`, then X-Ray's `UpdateTraceSegmentDestination` to
    `CloudWatchLogs` and, optionally, `UpdateIndexingRule`; a customer managed key on `aws/spans` only when
    X-Ray creates that log group. The prerequisites also list `application-signals:StartDiscovery` and the
    Application Signals service-linked role:
    <https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Enable-TransactionSearch.html>,
    <https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Transaction-Search.html>,
    <https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Transaction-Search-ingesting-span-log-groups.html>,
    <https://docs.aws.amazon.com/xray/latest/api/API_UpdateTraceSegmentDestination.html>,
    <https://docs.aws.amazon.com/xray/latest/api/API_UpdateIndexingRule.html>,
    <https://docs.aws.amazon.com/xray/latest/api/API_GetTraceSegmentDestination.html>. The API reference
    lists only `Destination`; botocore's model carries `CloudWatchLogsConfiguration`:
    <https://raw.githubusercontent.com/boto/botocore/develop/botocore/data/xray/2016-04-12/service-2.json>.
  - AgentCore's spans: since 2026-07-20 a new runtime delivers them to its own log group, with Transaction
    Search on, ADOT 0.18.0 or later and the execution role's `logs:PutResourcePolicy` on that group;
    `UNIFIED_TRACES_DESTINATION_ENABLED=false` sends them to `aws/spans`. `agentcore deploy` turns
    Transaction Search on unless `agentcore config transactionSearch false` is set:
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/observability-configure.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-permissions.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/release-notes.html>.
  - The providers: `aws_xray_trace_segment_destination` and `aws_xray_indexing_rule` new in the AWS
    provider's 6.46.0, the first with no key argument through 6.75.0;
    `awscc_xray_transaction_search_config` new in `awscc` 1.33.0, its key argument from 1.108.0; the
    CloudFormation type's create permissions name `application-signals:StartDiscovery` and
    `iam:CreateServiceLinkedRole`:
    <https://github.com/hashicorp/terraform-provider-aws/blob/main/CHANGELOG.md>,
    <https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/xray_trace_segment_destination>,
    <https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/xray_indexing_rule>,
    <https://github.com/hashicorp/terraform-provider-awscc/blob/main/CHANGELOG.md>,
    <https://registry.terraform.io/providers/hashicorp/awscc/latest/docs/resources/xray_transaction_search_config>,
    <https://github.com/hashicorp/terraform-provider-awscc/blob/main/internal/service/cloudformation/schemas/AWS_XRay_TransactionSearchConfig.json>,
    <https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-xray-transactionsearchconfig.html>.
  - The rates ([`PRICING.md`](PRICING.md)): the pricing page, whose per-GB figures render client-side and
    were taken from its worked examples, and the Region's offer files `AmazonCloudWatch` (version
    `20261125150240`) and `AWSXRay` (version `20261125150034`), read with no credential:
    <https://aws.amazon.com/cloudwatch/pricing/>,
    <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonCloudWatch/current/us-west-2/index.json>,
    <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSXRay/current/us-west-2/index.json>.
- **Amazon Bedrock AgentCore's web search and the AWS Agent Registry (read 2026-11-22, for `TM-28` and
  `SUP-176`).** Each page in its HTML form, through a page-reading agent.
  - The administrator guide's document history, its first 39,900 of 89,272 characters received verbatim:
    entries of 2026-11-13 for `SageMakerStudioProjectRoleMachineLearningPolicy` (the API key credential
    provider, the token vault, the web search tool, the Agent Registry and its service-linked role, KMS
    through Identity Center, `datazone:UpdateAssetOwner`) and `SageMakerStudioProjectUserRolePolicy`, and of
    2026-11-14 for the four execution policies of an IAM-mode domain; no entry after 2026-11-14:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/doc-history.html>.
  - The Web Search API, generally available 2026-11-10: `InvokeWebSearch` returns ranked results with text
    extracts from an Amazon-operated web index, filtered by domain and publication time. The guide gives the
    resource `arn:aws:bedrock-agentcore:<Region>:aws:tool/web-search.v1`, IAM authorization alone, the data
    plane endpoint and PrivateLink through `com.amazonaws.<region>.bedrock-agentcore`, `us-west-2` among its
    Regions, and CloudTrail data events, off by default, that log `webSearchId` and `maxResults` and not the
    query; no page states a retention or names another provider:
    <https://aws.amazon.com/about-aws/whats-new/2026/11/amazon-bedrock-agentcore-web-search-api/>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/web-search-api.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/web-search-api-get-started.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/web-search-api-privatelink.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/web-search-api-cloudtrail.html>.
  - The AWS Agent Registry: a record's type (MCP, Agent, Skills, Custom, Web bot), a description of up to
    4,096 characters, a descriptor, a source URL and a skill package of up to 5 MiB. Search returns approved
    records alone and is authorized per registry, so a record-level deny does not reach it.
    `SubmitRegistryRecordForApproval` moves a record to `PENDING_APPROVAL`, or approves it where the registry
    auto-approves, and `UpdateRegistryRecordStatus` approves, rejects and deprecates. The owner shares a
    registry through AWS RAM, with accounts outside the organization by invitation, under four managed
    permissions. The pages date the end of the preview `bedrock-agentcore` namespace's support 2026-10-30,
    log control-plane calls as management events, and give no Region list:
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/registry-key-capabilities.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/registry-create-manage-records.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/registry-cross-account-sharing.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/registry-iam-permissions.html>.
  - The rates, read with no credential ([`PRICING.md`](PRICING.md)): the price list's index, which names the
    service code `awsagentregistry`; AgentCore's `us-west-2` offer file, version `20261120191134`, with the
    web search tool's rows; the Agent Registry's region index and `us-west-2` offer file, version
    `20261106194856`:
    <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/index.json>,
    <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonBedrockAgentCore/current/us-west-2/index.json>,
    <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/awsagentregistry/current/region_index.json>,
    <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/awsagentregistry/current/us-west-2/index.json>.
- **AgentCore's built-in tools and the AWS Agent Registry in AWS's service reference (read 2026-11-22, for
  `TM-28`'s controls and `SUP-451`).** The JSON form, read with no credential, both files at version `v1.5`.
  AgentCore's 269 actions: `Start`, `Get` and `Stop` of `CodeInterpreterSession` and `BrowserSession`, and
  `InvokeCodeInterpreter`, on AWS's tool and the account's own (`code-interpreter` and
  `code-interpreter-custom`, `browser` and `browser-custom`); `ConnectBrowserAutomationStream` and
  `ConnectBrowserLiveViewStream` with no resource type; `InvokeWebSearch` on
  `arn:${Partition}:bedrock-agentcore:${Region}:${Account}:tool/web-search.v1`, and `InvokeWebAnswer` on
  `…:aws:tool/web-answer.v1`; `CreateAgentRuntime` keyed on `bedrock-agentcore:subnets` and
  `bedrock-agentcore:securityGroups`. The Agent Registry's 32 actions on three resource types, `publisher`
  with no Region:
  <https://servicereference.us-east-1.amazonaws.com/v1/bedrock-agentcore/bedrock-agentcore.json>,
  <https://servicereference.us-east-1.amazonaws.com/v1/agent-registry/agent-registry.json>.
- SageMaker Unified Studio's standard path read against the plan (read 2026-11-17, for 6d step 4.7 and
  decision 17, `TM-34`, `EXC-11` and Stage 19 decision 15). A notebook run in the background, on a schedule
  and as a workflow's *Notebook Operator* and *Notebook Sensor*:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/notebooks-schedule-runs.html>. The
  run's API, with its compute, network and timeout:
  <https://docs.aws.amazon.com/datazone/latest/APIReference/API_StartNotebookRun.html>. The RAM share of the
  domain to `sagemaker.amazonaws.com` a SageMaker data source needs, under
  `AWSRAMSageMakerServicePrincipalPermissionAmazonDataZoneDomain`:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/create-sagemaker-data-source.html>.
  RAM's pages for that share, read 2026-11-19 for Stage 17 3.3: `CreateResourceShare`, whose `sources`
  takes accounts, ARNs, organization ids or paths against a confused deputy, and whose
  `allowExternalPrincipals` defaults to `true`:
  <https://docs.aws.amazon.com/ram/latest/APIReference/API_CreateResourceShare.html>; a share with a
  service principal admits no other principal:
  <https://docs.aws.amazon.com/ram/latest/userguide/working-with-sharing-create.html>; the table of
  shareable resources, which marks `datazone:Domain` as not shareable with a service principal:
  <https://docs.aws.amazon.com/ram/latest/userguide/shareable.html>; and
  <https://docs.aws.amazon.com/ram/latest/userguide/getting-started-sharing.html>.
  The CI/CD CLI's repository, its guides and examples, `main` at `cdb8e3c18f` (2026-11-06):
  <https://github.com/aws/CICD-for-SageMakerUnifiedStudio>. Read again the same day: the release notes, the
  designations' examples, the Git connection pages and the `SageMakerAIDomain` blueprint's page, each listed
  above.
- The native notebook run's network (read 2026-11-18, for 6d decision 17 and step 4.7). The data type the
  run's `networkConfiguration` takes, `networkAccessType` required and `vpcId` required with `VPC_ONLY`:
  <https://docs.aws.amazon.com/datazone/latest/APIReference/API_NetworkConfig.html>. The run's compute, an
  `instanceType` matching `(ml|sc)\.…`:
  <https://docs.aws.amazon.com/datazone/latest/APIReference/API_ComputeConfig.html>. Native notebook kernels in
  the domain-level VPC, posted 2026-04-23, naming no API or console page:
  <https://aws.amazon.com/about-aws/whats-new/2026/04/sagemaker-unified-studio-vpc/>. The notebooks page of
  the user guide, which names no default network for a run:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/notebooks.html>. Read again the same
  night, each listed above: DataZone's service reference (version 1.5, `StartNotebookRun` with no condition
  key and no resource type), `API_StartNotebookRun.html` and the admin guide's `network-isolation.html`.
- The native notebook's image (read 2026-11-24, for `SUP-490`). The compute environment page, with the
  instance type, the storage, the 1-hour idle shutdown and the *Packages* panel, naming no image:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/manage-compute-environments.html>. The
  Spark Connect runtimes, Athena for Apache Spark the default:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/notebooks-spark-connect.html>. The
  product page, which calls the notebook serverless:
  <https://aws.amazon.com/sagemaker/unified-studio/notebooks/>. Read again the same day: the notebooks page,
  listed above, naming DuckDB 2.0 and no image.
- The `RedshiftServerless` blueprint and the consumer's workgroup (read 2026-11-18, for Stage 21 1.3 and 1.5).
  The workgroup's CloudFormation resource, `BaseCapacity`, `MaxCapacity` and `PricePerformanceTarget`:
  <https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-redshiftserverless-workgroup.html>.
  The API's `CreateWorkgroup`:
  <https://docs.aws.amazon.com/redshift-serverless/latest/APIReference/API_CreateWorkgroup.html>. The usage
  limits page, which gives no range for the maximum RPU:
  <https://docs.aws.amazon.com/redshift/latest/mgmt/serverless-workgroup-max-rpu.html>. The federated
  catalog's deletion, `glue delete-catalog` alone:
  <https://docs.aws.amazon.com/lake-formation/latest/dg/delete-rs-fed-catalog.html>. The admin guide's blueprints
  page: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/blueprints.html>. The resource
  provider's repository, which holds a README alone:
  <https://github.com/aws-cloudformation/aws-cloudformation-resource-providers-redshift-serverless>. Read again
  the same day, each listed above: the key-permissions page (one Redshift statement,
  `RedshiftCreateGrantKmsPermissions`), `create-ns-catalog.html` (its grant example spells
  `--cli-input-cli-json`), `redshift-ns-prereqs.html` (the data transfer role's policy holds no S3 action),
  `serverless_datasharing-register-namespace.html`, `iceberg-integration-register.html` (it spells
  `NamespaceIdentifer`), `managing-namespaces-datacatalog.html`, `serverless-capacity.html`,
  `serverless-billing.html`, `enable-disable-blueprints.html`, `supported-blueprints.html`, and AWS's SMUS-IaC
  sample's `child-stacks/sus-blueprints-stack.yaml` at commit `21ac412` (2025-10-29), which attaches the Redshift
  manage-access policy and the key statement and configures `Tooling`, `LakehouseCatalog` and `DataLake` alone.
- The catalog's runbook, `catalog.md` (read 2026-11-17, for Stage 20 steps 1.5 and 1.6). Business
  glossaries, the path *Manage → Catalog management → Business glossaries*, a term's README up to 4,096
  characters, *Is A Type of* and *Has Types* at most 10 each, a term on at most 10 assets, and when a
  glossary or a term can be deleted:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/manage-business-glossaries.html>.
  A subscription's revocation, *Revoke* under *Subscription requests → Access*, the option that keeps the
  asset in the targets, and no re-approval after a revoke:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/revoke-subscription.html>. Read again
  the same day, each listed above: the release notes (newest entry 2026-11-12), `update-metadata.html` (the
  *Catalog scope* filter, the *History* tab, *Re-publish asset*, *Share* to at most 10 projects),
  `create-data-source.html` (a database typed or picked from suggestions; a Redshift source takes include
  filters alone), `standardize-metadata-forms.html`, `create-new-data-product.html`,
  `publish-data-product.html`, the subscription and approval pages, and the lineage page's three node types;
  `create-data-asset-manually.html` returned its title alone.
- **Stage 17's readings that create nothing for 9.8, 10.7 and 10.11 (read 2026-11-24, for
  [Stage 17](plan/stages/stage-17-sandbox-machine-learning.md) steps 9.8, 10.7 and 10.11 and verifications li,
  liii, liv, lvii and lxi).** AWS's pages in their Markdown form, through two subagents of the session.
  - AgentCore's code archive: the common-issues page has the role that calls `CreateAgentRuntime` or
    `UpdateAgentRuntime` hold `s3:GetObject` on the object and `kms:Decrypt` on its customer managed key, while the
    same section's *"When this occurs"* line names the execution role, the Python guide's console section asks the
    execution role for S3 access, and the permissions page's direct-deploy example holds no `s3:` or `kms:`
    statement; the service stores the code in a service-owned bucket, `acr-code-*-<region>-an` in the example
    endpoint policy, under AWS owned keys, and reads it at each agent startup, through the runtime's VPC for a
    runtime created after the rollout that began on 2026-05-05; `requireServiceS3Endpoint` is refused on create:
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-code-deploy-common-issues.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-troubleshooting.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-get-started-code-deploy.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-get-started-code-deploy-python.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-get-started-code-deploy-node.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-security-best-practices.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-how-it-works.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agent-runtime-versioning.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agentcore-vpc.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore-control/latest/APIReference/API_VpcConfig.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore-control/latest/APIReference/API_S3Location.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore-control/latest/APIReference/API_Code.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore-control/latest/APIReference/API_CodeConfiguration.html>.
  - AgentCore's VPC condition keys: `EnforceVPCRuntime` denies `CreateAgentRuntime`, `UpdateAgentRuntime`,
    `CreateCodeInterpreter` and `CreateBrowser` when `bedrock-agentcore:subnets` and
    `bedrock-agentcore:securityGroups` are both null; `UpdateAgentRuntime`'s `networkConfiguration` is not
    required:
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/security-vpc-condition.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore-control/latest/APIReference/API_CreateAgentRuntime.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore-control/latest/APIReference/API_UpdateAgentRuntime.html>.
  - AgentCore's logs and traces: the service creates `/aws/bedrock-agentcore/runtimes/<agent_id>-<endpoint_name>`,
    no page names the writer of stdout, the execution role's examples carry the log, X-Ray and metric
    statements, and traces need CloudWatch Transaction Search:
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/observability.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/observability-configure.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/observability-get-started.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/observability-telemetry.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/observability-view.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/observability-runtime-metrics.html>,
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-permissions.html>.
  - AgentCore's service-linked roles: `AWSServiceRoleForBedrockAgentCoreNetwork`
    (`BedrockAgentCoreNetworkServiceRolePolicy` v1), created with a runtime in VPC mode, and
    `AWSServiceRoleForBedrockAgentCoreRuntimeIdentity`, created with any runtime created or updated since
    2025-10-13:
    <https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/service-linked-roles.html>,
    <https://docs.aws.amazon.com/aws-managed-policy/latest/reference/BedrockAgentCoreNetworkServiceRolePolicy.html>.
  - The service authorization reference, with an operations table in place of its *Dependent actions* column:
    `CreateAgentRuntime` also authorizes `CreateAgentRuntimeEndpoint`, `PassCapacityProvider`, `TagResource`
    and `iam:PassRole` to `bedrock-agentcore.amazonaws.com`; `CreateKnowledgeBase` has no resource type and
    authorizes `CreateKnowledgeBase`, `TagResource`, `AssociateThirdPartyKnowledgeBase` and `iam:PassRole` to
    `bedrock.amazonaws.com`, and `StartIngestionJob` `AssociateThirdPartyKnowledgeBase`; S3 Vectors' page has
    no operations table. `list_amazonbedrockagentcore.html`, `list_amazonbedrock.html` and
    `list_amazons3vectors.html` redirect to:
    <https://docs.aws.amazon.com/service-authorization/latest/reference/list_bedrock-agentcore.html>,
    <https://docs.aws.amazon.com/service-authorization/latest/reference/list_bedrock.html>,
    <https://docs.aws.amazon.com/service-authorization/latest/reference/list_s3vectors.html>.
  - A knowledge base on S3 Vectors: the service role's trust, model, S3 and `s3vectors` statements, with no
    statement for a vector key; `CreateDataSource`, `UpdateDataSource` and `StartIngestionJob` pass no role;
    `indexArn` alone, or `vectorBucketArn` with `indexName`; float32 alone, cosine or euclidean; a store created
    for the caller is the console's alone; Titan Text Embeddings V2 at 1,024, 512 or 256 dimensions; the
    guardrail's key enforced on the four invokes alone:
    <https://docs.aws.amazon.com/bedrock/latest/userguide/kb-permissions.html>,
    <https://docs.aws.amazon.com/bedrock/latest/userguide/encryption-kb.html>,
    <https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-setup.html>,
    <https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-create.html>,
    <https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-supported.html>,
    <https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-prereq-permissions-general.html>,
    <https://docs.aws.amazon.com/bedrock/latest/userguide/model-parameters-titan-embed-text.html>,
    <https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-permissions-id.html>,
    <https://docs.aws.amazon.com/bedrock/latest/APIReference/API_agent_CreateKnowledgeBase.html>,
    <https://docs.aws.amazon.com/bedrock/latest/APIReference/API_agent_StorageConfiguration.html>,
    <https://docs.aws.amazon.com/bedrock/latest/APIReference/API_agent_S3VectorsConfiguration.html>,
    <https://docs.aws.amazon.com/bedrock/latest/APIReference/API_agent_BedrockEmbeddingModelConfiguration.html>,
    <https://docs.aws.amazon.com/bedrock/latest/APIReference/API_agent_CreateDataSource.html>,
    <https://docs.aws.amazon.com/bedrock/latest/APIReference/API_agent_StartIngestionJob.html>.
  - S3 Vectors: `kms:Decrypt` required for every vector-level operation; the condition keys
    `s3vectors:kmsKeyArn` and `s3vectors:sseType` on the creates; `s3-vectors-setting-up.html` and
    `s3-vectors-bucket-encryption.html`, linked from Bedrock's pages, redirect to the guide's root:
    <https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-vectors-data-encryption.html>,
    <https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-vectors-create-index.html>,
    <https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-vectors-index-create.html>,
    <https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-vectors-bedrock-kb.html>,
    <https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-vectors-limitations.html>,
    <https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-vectors-access-management.html>,
    <https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-vectors-iam-policies.html>,
    <https://docs.aws.amazon.com/AmazonS3/latest/API/API_S3VectorBuckets_PutVectors.html>,
    <https://docs.aws.amazon.com/AmazonS3/latest/API/API_S3VectorBuckets_CreateIndex.html>.
  - The providers: the aws provider's `aws_s3vectors_vector_bucket`, `aws_s3vectors_index` and
    `aws_s3vectors_vector_bucket_policy` since 6.24.0, the index's `encryption_configuration` and
    `metadata_configuration` since 6.26.0, a knowledge base's `s3_vectors_configuration` since 6.27.0; awscc's
    `awscc_s3vectors_*` since 1.62.0, the index's `encryption_configuration` since 1.67.0. Each provider's
    resource pages were read on `main` and at the release tags named:
    <https://github.com/hashicorp/terraform-provider-aws/blob/main/CHANGELOG.md>,
    <https://github.com/hashicorp/terraform-provider-awscc/blob/main/CHANGELOG.md>.
  - SageMaker Pipelines: the definition's JSON schema admits a parameter for each item of
    `VpcConfig.Subnets` and `SecurityGroupIds` or for the whole list; the SDK v2 types each item
    `Union[str, PipelineVariable]`; an update that changes the definition creates a version, one that changes
    nothing while passing aliases fails, and one that changes nothing without aliases is not described:
    <https://aws-sagemaker-mlops.github.io/sagemaker-model-building-pipeline-definition-JSON-schema/>,
    <https://github.com/aws-sagemaker-mlops/sagemaker-model-building-pipeline-definition-JSON-schema>,
    <https://docs.aws.amazon.com/sagemaker/latest/dg/build-and-manage-parameters.html>,
    <https://docs.aws.amazon.com/sagemaker/latest/dg/pipelines-version-aliases.html>,
    <https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_UpdatePipeline.html>,
    <https://github.com/aws/sagemaker-python-sdk/blob/master-v2/src/sagemaker/network.py>,
    <https://sagemaker.readthedocs.io/en/v2.256.0/amazon_sagemaker_model_building_pipeline.html>,
    <https://sagemaker.readthedocs.io/en/v2.256.0/api/utility/network.html>,
    <https://pypi.org/pypi/sagemaker/json>.
- **SageMaker Unified Studio's forms of a data product beyond a Glue table (read 2026-11-17, for
  [Stage 21](plan/stages/stage-21-redshift-s3-data-products.md) questions 2, 3, 5, 7 and 8).** The managed asset
  types, *"Lake Formation-managed AWS Glue Data Catalog tables, AWS Glue Data Catalog views (Multi Dialect
  Views), and Amazon Redshift tables and views"*, and a section on cross-Region subscriptions, *"across all
  standard (non-opt-in) AWS Regions"* with the data lake or data warehouse blueprint enabled in both, which
  contradicts the Glue and Redshift pages:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/grant-access-to-unmanaged-asset.html>.
  A Redshift asset's fulfilment into *"the Amazon Redshift Serverless workgroup created for the project"*: a
  grant in one database, a view across databases, a datashare and a view across clusters, the same across
  accounts, and *"Cross-Region data sharing using Amazon Redshift is not supported."*:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/grant-access-to-redshift-asset.html>.
  A Glue asset's, read by *"Amazon Athena, Amazon Redshift, or Spark"*, with no cross-Region sharing and no
  cross-account sharing of a federated catalog's assets:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/grant-access-to-glue-asset.html>. A
  Redshift data source, which imports *"technical metadata of database tables and views"*:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/create-redshift-data-source.html>. A
  Glue data source's catalog, picked from the dropdown or typed:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/data-source-glue.html>. Data
  products, their creation and their subscription, no asset type named:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/data-products.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/create-new-data-product.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/subscribe-data-product.html> and
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/subscribe-to-data-assets-managed.html>.
  The S3 Object Collection, its curation, and its subscription through S3 Access Grants, read-only or read and
  write, with up to 20 minutes of access after a revocation:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/data-s3.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/data-s3-publish.html> and
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/connecting-amazon-s3.html>. A
  project's Redshift compute, created or connected, and the lakehouse page:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/compute-redshift.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/compute-add-new-redshift-serverless.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/adding-a-existing-compute-connection.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/compute-prerequisite-redshift.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/gs-admin-setup.html> and
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/lakehouse.html>. Redshift lineage:
  the support matrix, the capture from a data connection, the connection's credentials holding
  *"`sys:operator` role"* and `SELECT` on all tables, and what the parser leaves out (external tables, `COPY`
  and `UNLOAD`, `MERGE` and `UPDATE`, datashares, events over 16 MB):
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/datazone-support-matrix.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/datazone-data-lineage-automate-capture-from-data-connections.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/datazone-data-lineage-permissions.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/datazone-lineage-troubleshooting.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/datazone-data-lineage.html> and
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/datazone-data-lineage-support.html>.
  Domains, domain units, and owner and consumer projects:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/concepts.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/domain-units.html> and
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/what-is-sagemaker-unified-studio.html>.
  `CreateSubscriptionTarget` and its form, which name no Redshift type:
  <https://docs.aws.amazon.com/datazone/latest/APIReference/API_CreateSubscriptionTarget.html> and
  <https://docs.aws.amazon.com/datazone/latest/APIReference/API_SubscriptionTargetForm.html>. What's New's
  search renders by script and returned nothing to the fetcher; its recent feed and the Big Data Blog's index
  held no post on how to organize these pieces: <https://aws.amazon.com/about-aws/whats-new/recent/feed/> and
  <https://aws.amazon.com/blogs/big-data/>.
- **The portal's *Create table → Redshift table* and a namespace's default IAM role (read 2026-11-17, for
  [Stage 21](plan/stages/stage-21-redshift-s3-data-products.md) step 2.8).** The portal's page on creating a
  table is an empty stub in every form read, English and Japanese, and the guide's PDF failed:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/create-new-catalog-table.html>. The
  Query editor v2's load from a local file uploads to a bucket and runs a `COPY`, 100 MB at most, and names no
  role: <https://docs.aws.amazon.com/redshift/latest/mgmt/query-editor-v2-loading.html>,
  <https://docs.aws.amazon.com/redshift/latest/mgmt/query-editor-v2-loading-data-local.html> and
  <https://aws.amazon.com/blogs/big-data/data-load-made-easy-and-secure-in-amazon-redshift-using-query-editor-v2/>.
  `COPY`'s `IAM_ROLE default` uses *"the IAM role that is set as default and associated with the cluster"*,
  and `DEFAULT_IAM_ROLE` *"returns none if there isn't any default IAM role associated"*:
  <https://docs.aws.amazon.com/redshift/latest/dg/copy-parameters-authorization.html>,
  <https://docs.aws.amazon.com/redshift/latest/dg/r_DEFAULT_IAM_ROLE.html>,
  <https://docs.aws.amazon.com/redshift/latest/mgmt/default-iam-role.html> and
  <https://aws.amazon.com/blogs/big-data/use-the-default-iam-role-in-amazon-redshift-to-simplify-accessing-other-aws-services/>.
  A namespace's `DefaultIamRoleArn` beside its `IamRoles`, and the service's refusal of a default outside the
  list:
  <https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-redshiftserverless-namespace.html>
  and <https://github.com/hashicorp/terraform-provider-aws/issues/28980>. `ASSUMEROLE` held by `PUBLIC` until
  revoked: <https://docs.aws.amazon.com/redshift/latest/dg/r_GRANT-usage-notes.html>.
- **Custom designations by API, and the versions of the domain's RAM permission (read 2026-11-19, for
  [Stage 19](plan/stages/stage-19-smus-native-data-product.md) decision 15 (d), 4.12 and xxvi).**
  `CreateDesignation`, `GetDesignation` and `ListDesignations`: `policy` is a Cedar permit policy of up to
  10,000 characters, deletion protection defaults to on, and no page shows a policy's syntax:
  <https://docs.aws.amazon.com/datazone/latest/APIReference/API_CreateDesignation.html>,
  <https://docs.aws.amazon.com/datazone/latest/APIReference/API_GetDesignation.html>,
  <https://docs.aws.amazon.com/datazone/latest/APIReference/API_ListDesignations.html>; the CLI's reference,
  with no `--policy` example: <https://docs.aws.amazon.com/cli/latest/reference/datazone/create-designation.html>.
  The designation permissions page, each category's choices by label with their API lists, and the managed
  designations' Cedar text, which differs from what `get-designation` returns (`SUP-385`):
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/designation-permissions.html>; the
  designations page, the Data Agent required in every custom designation:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/designations.html>; the examples:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/example-designations.html>; a
  designation assigned when a member is added or edited, one by direct assignment and others inherited
  through groups, read for 4.12's membership command:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/assign-designations.html>. The
  action-group identifiers a custom designation's policy names (`SUP-384`), read from a designation made in
  the portal (Classmethod, 2026-11-02):
  <https://dev.classmethod.jp/en/articles/20261101-amazon-smus-custom-designations/>. The IAM reference,
  served to the fetcher in part: the designation actions' access levels, and
  `GetSystemTableExportConfiguration` in its summarised half alone:
  <https://docs.aws.amazon.com/service-authorization/latest/reference/list_amazondatazone.html>. RAM: a share
  keeps its permission's version until it is moved, only the default version attaches, and an AWS managed
  permission's move is final:
  <https://docs.aws.amazon.com/ram/latest/userguide/security-ram-permissions.html>,
  <https://docs.aws.amazon.com/ram/latest/userguide/working-with-sharing-update-permissions.html>,
  <https://docs.aws.amazon.com/ram/latest/userguide/working-with-sharing-update.html>;
  `AssociateResourceSharePermission` takes only the default version, and `ReplacePermissionAssociations`
  moves every share of a permission asynchronously:
  <https://docs.aws.amazon.com/ram/latest/APIReference/API_AssociateResourceSharePermission.html>,
  <https://docs.aws.amazon.com/ram/latest/APIReference/API_ReplacePermissionAssociations.html>.

- **SageMaker Pipelines — a step's job and its tags (read 2026-11-22, for `SUP-467`).** Searched for a
  reserved tag prefix in a step's arguments and for the tags a step's job receives; neither page names
  either. The step metadata an execution's steps return:
  <https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_PipelineExecutionStepMetadata.html>.
  Pipelines' IAM access management:
  <https://docs.aws.amazon.com/en_us/sagemaker/latest/dg/build-and-manage-access.html>.

- **Deleting a DataZone asset (read 2026-11-23, for Stage 20 8.6's deletion in R2).** The user guide:
  *"To delete an asset, you must be the owner or the contributor of the project"* to which it belongs, and a
  listing with subscribers is refused until they are revoked:
  <https://docs.aws.amazon.com/datazone/latest/userguide/delete-data-asset.html>. `DeleteAsset`'s reference
  refuses an asset linked to a draft or published data product or referenced by an asset filter:
  <https://docs.aws.amazon.com/datazone/latest/APIReference/API_DeleteAsset.html>. The SageMaker Unified
  Studio pages of the same subject rendered no body to a fetch.

- **A DataZone data source's schedule (read 2026-11-24, for `SUP-489`).** Searched for an offset, a delay or a
  window between a scheduled run and its cron; no page names one. `ScheduleConfiguration`, the cron and the
  timezone: <https://docs.aws.amazon.com/datazone/latest/APIReference/API_ScheduleConfiguration.html>;
  `CreateDataSource`'s `schedule`:
  <https://docs.aws.amazon.com/datazone/latest/APIReference/API_CreateDataSource.html>; the run preference in
  the DataZone guide: <https://docs.aws.amazon.com/datazone/latest/userguide/create-glue-data-source.html>; the
  run schedule in SageMaker Unified Studio's:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/create-data-source.html>.

- **The connection magics' library in a space (read 2026-12-04, for `SUP-519`).** The SageMaker Distribution
  4.5.2-cpu's conda lock names `sagemaker-studio-dataengineering-sessions` 1.3.25, `sagemaker-studio` 1.1.32,
  `sagemaker-studio-sparkmagic-lib` 0.2.0, Python 3.12.14 and boto3 1.43.75:
  <https://raw.githubusercontent.com/aws/sagemaker-distribution/main/build_artifacts/v4/v4.5/v4.5.2/cpu.env.out>.
  PyPI's metadata of the first links no source repository, and dates its wheels, 1.3.25 uploaded 2026-08-28 and
  1.3.29, the newest, 2026-11-17: <https://pypi.org/pypi/sagemaker-studio-dataengineering-sessions/json>. The
  second's README gives `proj.s3.root` as *"S3 path of project root directory"*:
  <https://pypi.org/pypi/sagemaker-studio/1.1.32/json>. PyPI's inspector answered a client challenge and
  pypi-browser.org HTTP 403 to an automated read, so the code was read in the 1.3.25 wheel itself, downloaded on
  the user's word for 6d 2.8 step 1 from the URL, size and SHA-256 PyPI's metadata of 1.3.25 gives,
  <https://pypi.org/pypi/sagemaker-studio-dataengineering-sessions/1.3.25/json>:
  <https://files.pythonhosted.org/packages/5b/e7/aa2641b5da03737bfa360a5dea7230a736cbd5ceb3ce5b639390caa85df3/sagemaker_studio_dataengineering_sessions-1.3.25-py3-none-any.whl>.

- **The provisioning policy's v86 (read 2026-12-04, for [`upstream-releases.md`](plan/upstream-releases.md),
  `SUP-005` and open question 22).** IAM's service reference v1.5 for RAM: `ram:ListResource*` matches
  `ListResources`, `ListResourceSharePermissions` and `ListResourceTypes`, all three list actions, and
  `ram:ResourceShareName` is a key of the `resource-share` and `resource-share-invitation` types, which
  `CreateResourceShare`, `AssociateResourceShare`, `DisassociateResourceShare`, `DeleteResourceShare` and
  `AcceptResourceShareInvitation` act on:
  <https://servicereference.us-east-1.amazonaws.com/v1/ram/ram.json>. The same for EKS:
  `CreatePodIdentityAssociation` acts on a `cluster` and takes `aws:RequestTag`, and
  `DeletePodIdentityAssociation` acts on a `podidentityassociation`, both types carrying
  `aws:ResourceTag`: <https://servicereference.us-east-1.amazonaws.com/v1/eks/eks.json>. AWS's managed policy
  reference showed v86, edited 2026-11-17 21:17 UTC, at 15:27 UTC:
  <https://docs.aws.amazon.com/aws-managed-policy/latest/reference/SageMakerStudioProjectProvisioningRolePolicy.html>.
  The admin guide's document history names the provisioning policy last on 2026-08-24, v82's date, and its
  latest entry is of 2026-11-20, for `SageMakerStudioEMRInstanceRolePolicy`:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/doc-history.html>.

## Data platform

- AWS Glue Data Catalog: <https://docs.aws.amazon.com/glue/latest/dg/catalog-and-crawler.html>.

- **A Glue Spark job writing a Lake Formation table: full-table access (read 2026-10-23, for Stage 9
  step 2.4's proof job).** *"AWS Glue 5.0 and above supports Full Table Access (FTA) control in Apache
  Spark"*, the mode that *"enables read and write operations from your AWS Glue Spark jobs on AWS Lake
  Formation registered tables when the job role has full table access"*; fine-grained access reads only,
  and *"a job cannot simultaneously run Full Table Access (FTA) and Fine-Grained Access Control (FGAC)"*.
  Its first step is Lake Formation's application integration setting (*"allow third-party query engines
  to access data without the IAM session tag validation"*, `AllowFullTableExternalDataAccess`), its IAM
  need `lakeformation:GetDataAccess` beside the Glue catalog actions (`glue:UpdateTable` among them), and
  its Lake Formation need *"ALL permission"* for a job that writes or deletes, `SELECT` for a read. The
  Iceberg catalog's settings: `spark.sql.catalog.<name>.glue.lakeformation-enabled=true` with
  `glue.id`/`glue.account-id`, `catalog-impl` `GlueCatalog`, `io-impl` `S3FileIO`, EMRFS's
  `fs.s3.credentialsResolverClass` `AWSLakeFormationCredentialResolver` and the directory-object settings;
  *"Full Table Access works exclusively with EMR Filesystem (EMRFS)"*:
  <https://docs.aws.amazon.com/glue/latest/dg/security-access-control-fta.html>. The setting's page,
  console and `put-data-lake-settings`, which says in neither which account's setting a cross-account
  vend reads: <https://docs.aws.amazon.com/lake-formation/latest/dg/full-table-credential-vending.html>.

- **A workflow's Glue job task reproduced with boto3 from a space (read 2026-12-02, for
  [`examples/space-glue-job/`](../examples/space-glue-job/README.md)).** boto3's Glue client, one page per
  call the example makes: <https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/get_job.html>,
  <https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/create_job.html>,
  <https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/update_job.html>,
  <https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/delete_job.html>,
  <https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/get_tags.html>,
  <https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/tag_resource.html>,
  <https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/untag_resource.html>,
  <https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/start_job_run.html>,
  <https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/get_job_run.html> and
  <https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/get_job_runs.html>. S3's and
  CloudWatch Logs': <https://docs.aws.amazon.com/boto3/latest/reference/services/s3/client/put_object.html>,
  <https://docs.aws.amazon.com/boto3/latest/reference/services/s3/client/list_objects_v2.html>,
  <https://docs.aws.amazon.com/boto3/latest/reference/services/s3/client/get_object.html>,
  <https://docs.aws.amazon.com/boto3/latest/reference/services/s3/client/delete_objects.html>,
  <https://docs.aws.amazon.com/boto3/latest/reference/services/logs/client/describe_log_streams.html> and
  <https://docs.aws.amazon.com/boto3/latest/reference/services/logs/client/get_log_events.html>. The Glue
  API's job actions and structures: <https://docs.aws.amazon.com/glue/latest/dg/aws-glue-api-jobs-job.html>;
  the run actions, the run structure and its states:
  <https://docs.aws.amazon.com/glue/latest/dg/aws-glue-api-jobs-runs.html>. Logging for Glue jobs, the page
  that documents `--custom-logGroup-prefix`, sends a script's output to `<prefix>/output` and Spark's logs
  to `<prefix>/error`, and names the streams `<run id>-driver` and `<run id>-<executor number>`:
  <https://docs.aws.amazon.com/glue/latest/dg/monitor-continuous-logging.html>. `getResolvedOptions`:
  <https://docs.aws.amazon.com/glue/latest/dg/aws-glue-api-crawler-pyspark-extensions-get-resolved-options.html>.
  The worker types, G.1X one DPU of 4 vCPU and 16 GB running one executor:
  <https://docs.aws.amazon.com/glue/latest/dg/add-job.html>. Glue 6.0 runs Spark 4.1.1 and Python 3.13:
  <https://docs.aws.amazon.com/glue/latest/dg/release-notes.html>. Spark 4.1.1's CSV source, its
  performance tuning and the RDD programming guide:
  <https://spark.apache.org/docs/4.1.1/sql-data-sources-csv.html>,
  <https://spark.apache.org/docs/4.1.1/sql-performance-tuning.html>,
  <https://spark.apache.org/docs/4.1.1/rdd-programming-guide.html>; PySpark's pages for the calls the job
  makes: <https://spark.apache.org/docs/4.1.1/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrameReader.csv.html>,
  <https://spark.apache.org/docs/4.1.1/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.cache.html>,
  <https://spark.apache.org/docs/4.1.1/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.explain.html>,
  <https://spark.apache.org/docs/4.1.1/api/python/reference/pyspark.sql/api/pyspark.sql.functions.spark_partition_id.html>,
  <https://spark.apache.org/docs/4.1.1/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.coalesce.html>,
  <https://spark.apache.org/docs/4.1.1/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.sortWithinPartitions.html>
  and <https://spark.apache.org/docs/4.1.1/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrameWriter.mode.html>.
  The operator's order of calls is read from the provider's `hooks/glue.py` and `operators/glue.py` at
  `providers-amazon/9.38.0`, recorded under the CI/CD CLI's entry of 2026-11-13.

- Redshift and the Glue Data Catalog, both directions (read 2026-09-13, for Stage 6f's institutional pattern). A Redshift provisioned cluster or serverless namespace registered to the Data Catalog becomes a federated catalog (namespace → multi-level catalog, database → catalog, schema → database, table → table), governed by Lake Formation and queried by Iceberg-compatible engines such as Athena and EMR Serverless: <https://docs.aws.amazon.com/lake-formation/latest/dg/managing-namespaces-datacatalog.html>. Redshift reads the Data Catalog through the `awsdatacatalog` database (RA3 or Serverless; `data_catalog_auto_mount`), and *"Queries against the `awsdatacatalog` database can only be read-only"*: <https://docs.aws.amazon.com/redshift/latest/mgmt/query-editor-v2-glue.html>. The crawler's data stores: S3, DynamoDB, Delta Lake, Iceberg and Hudi natively; Amazon Redshift, Snowflake, Aurora, MariaDB, SQL Server, MySQL, Oracle and PostgreSQL over JDBC; MongoDB, MongoDB Atlas and DocumentDB through the MongoDB client: <https://docs.aws.amazon.com/glue/latest/dg/crawler-data-stores.html>.
- Redshift as the warehouse for a Glue-catalog product (read 2026-10-28, for
  [Stage 19](plan/stages/stage-19-smus-native-data-product.md) question 3 and decision 9).
  `awsdatacatalog` from a Serverless workgroup: the federated user, `USAGE` to `IAMR:`, read-only, the
  `CREATE TABLE AS` example, `data_catalog_auto_mount`:
  <https://docs.aws.amazon.com/redshift/latest/mgmt/query-editor-v2-glue.html>; the integrated data lake
  query engine of RG and Serverless, no Spectrum charge:
  <https://docs.aws.amazon.com/redshift/latest/gsg/data-lake.html>; Lake Formation vending to Spectrum,
  permissions by database user, no role chaining:
  <https://docs.aws.amazon.com/redshift/latest/dg/spectrum-lake-formation.html>,
  <https://docs.aws.amazon.com/redshift/latest/dg/c-getting-started-using-spectrum.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/RSPC-lf.html>; Iceberg v1 to v3 read, Lake
  Formation fine-grained access on Iceberg, `INSERT INTO` or `CREATE TABLE AS` from an Iceberg table and
  no `COPY` from one, Iceberg writes through `awsdatacatalog`:
  <https://docs.aws.amazon.com/redshift/latest/dg/querying-iceberg.html>,
  <https://docs.aws.amazon.com/redshift/latest/dg/iceberg-writes.html>,
  <https://docs.aws.amazon.com/redshift/latest/dg/iceberg-writes-sql-syntax.html>; `COPY` from Parquet
  and the auto-copy job on an S3 event integration:
  <https://docs.aws.amazon.com/redshift/latest/dg/copy-usage_notes-copy-from-columnar.html>,
  <https://docs.aws.amazon.com/redshift/latest/dg/loading-data-copy-job.html>; zero-ETL sources, none of
  them S3, Iceberg or a Glue table: <https://docs.aws.amazon.com/redshift/latest/mgmt/zero-etl-using.html>,
  <https://docs.aws.amazon.com/glue/latest/dg/zero-etl-using.html>,
  <https://docs.aws.amazon.com/glue/latest/dg/zero-etl-target.html>; materialized views over data lake
  tables, incremental on Iceberg, Iceberg materialized views registered in the Data Catalog and refreshed
  by hand, Lake Formation's changes unverified on a view:
  <https://docs.aws.amazon.com/redshift/latest/dg/materialized-view-create-sql-command.html>,
  <https://docs.aws.amazon.com/redshift/latest/dg/materialized-view-refresh.html>,
  <https://docs.aws.amazon.com/redshift/latest/dg/materialized-view-external-table.html>,
  <https://docs.aws.amazon.com/redshift/latest/dg/materialized-view-iceberg.html>; a namespace registered
  as a federated catalog, mounted as an external database, its Region list without `US West (Oregon)`,
  and its limits (no materialized view, no external schema):
  <https://docs.aws.amazon.com/redshift/latest/dg/iceberg-integration_overview.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/query-redshift-fed-catalog.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/notes-ns-catalog.html>. Prices: the Oregon
  offer file (0.36 USD per RPU-hour, 0.024 per GB-month, 5.00 per TB of data scan):
  <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonRedshift/current/us-west-2/index.csv>;
  the pricing page (4 to 1024 RPUs, the 60-second minimum, Serverless data lake queries included in the
  RPU-hours, no zero-ETL fee, the 300 USD trial): <https://aws.amazon.com/redshift/pricing/>,
  <https://aws.amazon.com/redshift/free-trial/>,
  <https://docs.aws.amazon.com/redshift/latest/mgmt/serverless-billing.html>; the 4 RPU floor
  (2025-06-30): <https://aws.amazon.com/about-aws/whats-new/2025/06/amazon-redshift-serverless-4-rpu-capacity-option>;
  DataZone's pricing (metadata 0.40 per GB-month with 20 MB free, requests 10.00 per 100,000 with 4,000
  free, 1.776 per compute unit with 0.2 free, no charge for a subscription or a data product):
  <https://aws.amazon.com/datazone/pricing/>; SageMaker's page naming the Catalog's charge:
  <https://aws.amazon.com/sagemaker/pricing/>; Glue's catalog free tier and DPU-hour, Lake Formation
  free, Athena's example rate: <https://aws.amazon.com/glue/pricing/>,
  <https://aws.amazon.com/lake-formation/pricing/>, <https://aws.amazon.com/athena/pricing/>.

- Iceberg materialized views, Redshift's and Glue's (read 2026-12-04, Glue's and Lake Formation's pages by
  a subagent, for [Stage 19](plan/stages/stage-19-smus-native-data-product.md) xiv's table). Redshift's
  `USING ICEBERG` over `awsdatacatalog`, its sources Iceberg at format version 2 or lower in the view's own
  account and Region with no Lake Formation filter, the caller's `CREATE TABLE` in the target database and
  the definer's `SELECT` on the sources, the refresh by hand:
  <https://docs.aws.amazon.com/redshift/latest/dg/materialized-view-iceberg.html>,
  <https://docs.aws.amazon.com/redshift/latest/dg/materialized-view-create-sql-command.html>,
  <https://aws.amazon.com/about-aws/whats-new/2026/10/redshift-iceberg-materialized-views>. Glue's own,
  built by Spark on Glue 5.1 and later and refreshed on managed Spark compute, under the same account and
  Region rule: <https://docs.aws.amazon.com/glue/latest/dg/materialized-views.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/materialized-views.html>,
  <https://aws.amazon.com/about-aws/whats-new/2025/11/aws-glue-apache-iceberg-based-materialized-views>.
  Read again 2026-12-11 by a subagent, for xiv's preparation, with the pages on the refresh, the drop, the
  refresh records and Iceberg writes: the refresh and the drop by the owner alone, the drop leaving the data
  and metadata files in S3, Iceberg DDL refused in a multi-statement transaction, federated identity
  unsupported for Iceberg writes, both refresh records listing Iceberg views, and a view over lake tables
  still queryable after Lake Formation's `SELECT` on its source is removed:
  <https://docs.aws.amazon.com/redshift/latest/dg/materialized-view-refresh-sql-command.html>,
  <https://docs.aws.amazon.com/redshift/latest/dg/materialized-view-drop-sql-command.html>,
  <https://docs.aws.amazon.com/redshift/latest/dg/r_SVL_MV_REFRESH_STATUS.html>,
  <https://docs.aws.amazon.com/redshift/latest/dg/SYS_MV_REFRESH_HISTORY.html>,
  <https://docs.aws.amazon.com/redshift/latest/dg/materialized-view-refresh.html>,
  <https://docs.aws.amazon.com/redshift/latest/dg/materialized-view-external-table.html>,
  <https://docs.aws.amazon.com/redshift/latest/dg/iceberg-writes.html>,
  <https://docs.aws.amazon.com/redshift/latest/dg/iceberg-writes-sql-syntax.html>,
  <https://docs.aws.amazon.com/redshift/latest/dg/iceberg-writes-transaction-semantics.html>,
  <https://docs.aws.amazon.com/redshift/latest/dg/querying-iceberg.html>.

- **Redshift-managed VPC endpoints and their billing (read 2026-11-22 by a subagent, for `SUP-455`).** The
  page on Redshift-managed VPC endpoints, which PrivateLink powers, says under its considerations *"For
  information about pricing, see AWS PrivateLink pricing."*:
  <https://docs.aws.amazon.com/redshift/latest/mgmt/managing-cluster-cross-vpc.html>. The Serverless
  connection page and the pricing page say nothing of the endpoint Redshift creates for a workgroup:
  <https://docs.aws.amazon.com/redshift/latest/mgmt/serverless-connecting.html>,
  <https://aws.amazon.com/redshift/pricing/>.

- **Redshift Serverless — capacity, billing, network and audit (read 2026-09-19, for
  [D40](plan/decisions/D40-redshift-warehouse.md) and
  [Stage 5b](plan/stages/stage-05b-redshift-serverless.md)).** Five pages, and each one contributed a fact the
  stage is built on.
  *Compute capacity*: *"You can adjust the **Base capacity** setting from 4 RPUs to 512 RPUs. You can set this
  value to 4 RPUs, or in units of 8 at or above 8 RPUs"*; one RPU is 16 GB of memory; 4 RPUs supports up to
  32 TB of managed storage, 64 GB of memory and *"a maximum of 100 columns per table"*; **the ratchet** —
  *"Once you scale your data warehouse beyond 4 RPUs, your data warehouse will continue to use more RPUs, and
  Amazon Redshift won't scale your data warehouse back down to 4 RPUs"*; `us-west-2` is one of the **ten
  Regions** where 4 RPUs is offered; *"We do not recommend using this feature for 4 Base RPU"* about AI-driven
  scaling, while *"The price-performance target is enabled by default for all new Serverless workgroups and is
  set to **Balanced**"*; and *"**Max capacity** and **Max RPU-hours** … Amazon Redshift Serverless always
  honors and enforces these settings, regardless of the price-performance target setting"*:
  <https://docs.aws.amazon.com/redshift/latest/mgmt/serverless-capacity.html>.
  *Billing*: *"The minimum charge is for 60 seconds of resource usage, metered on a per-second basis"*;
  *"If you don't end or roll back an open transaction, Amazon Redshift Serverless continues to use RPUs"*, with
  `SESSION TIMEOUT` at 3600 s idle and 21600 s for an open transaction; *"If you run a query and cancel it
  before it finishes, you are still billed for the time the query ran"*; *"In some cases, RPU capacity can
  remain at a higher setting for a period after query load falls. We recommend that you set maximum RPU hours
  in the console to guard against unexpected cost"*; *"Amazon Redshift Serverless treats all incoming queries
  as billable user activity, including lightweight health-check queries sent by connection pools"*; and free-trial
  usage *"does not appear in the billing console"* until the trial ends:
  <https://docs.aws.amazon.com/redshift/latest/mgmt/serverless-billing.html>.
  *Considerations*: *"Two subnets (without EVR) – You must have at least two subnets, and they must span across
  two Availability Zones"* and three only with Enhanced VPC Routing; *"you must have at least three free IP
  addresses available in each subnet"* without EVR; online patching applies within 14 days during idle periods
  and *"If no 15-minute idle period occurs within 14 days, your Serverless endpoint may experience brief
  unavailability"*; max query execution time 0–86,399 s:
  <https://docs.aws.amazon.com/redshift/latest/mgmt/serverless-usage-considerations.html>.
  *Audit logging*: the log group is `/aws/redshift/<namespace>/<log_type>`, and *"A log group with the specified
  name doesn't exist… The log group uses the default log-retention period of **Never Expire**"* while *"A log
  group with the specified name exists. Redshift exports log data using the existing log group"* — the documented
  reason [Stage 5b](plan/stages/stage-05b-redshift-serverless.md) 1.2 creates the three groups before the
  namespace can. The same page carries the metric list: `ComputeCapacity` (*"Average number of compute units
  allocated during the past 30 minutes"*), `ComputeSeconds`, `UsageLimitConsumed`/`UsageLimitAvailable`,
  `DataStorage`, `DatabaseConnections` and
  `ExtraComputeForAutomaticOptimizationChargedSeconds`; `ChargedSeconds`, which CloudWatch publishes for the
  workgroup, is not on it (read 2026-10-18):
  <https://docs.aws.amazon.com/redshift/latest/mgmt/serverless-audit-logging.html>.
  *Cross-database queries*: the page carries **both** *"When you query database objects on any other
  unconnected databases, you have read access only to those database objects"* and *"You can write from
  databases that you are connected to, and also write from any other database that you have permissions to"* —
  which is why D40 puts the two classes of database in two accounts rather than in one namespace:
  <https://docs.aws.amazon.com/redshift/latest/dg/cross-database-overview.html>.

- **Redshift — the admin secret's rotation (read 2026-10-20, for `EXC-13`'s first rotation).**
  *Managing Amazon Redshift admin passwords using AWS Secrets Manager*: Redshift *"rotates the secret every
  30 days by default"*, and among the considerations a serverless namespace with no workgroup associated
  at a rotation means *"the rotation will fail and won't try to rotate it again"*. On 2026-10-20 the first
  scheduled rotation ran with no workgroup and Secrets Manager logged `RotationSucceeded`
  ([Stage 5b](plan/stages/stage-05b-redshift-serverless.md)'s log, 2026-10-20):
  <https://docs.aws.amazon.com/redshift/latest/mgmt/redshift-secrets-manager-integration.html>.

- **Redshift — where a query runs, and the serverless per-query limit (read 2026-10-18, for
  [Stage 5b](plan/stages/stage-05b-redshift-serverless.md)'s owed reading of `max_query_execution_time`).**
  *Leader node–only functions*: a query that references only `PG_` catalog tables, or no table, *"runs
  exclusively on the leader node"*; one over user tables or `STL`/`SVV` views is distributed. The
  2026-09-20 runaway read only `pg_attribute`:
  <https://docs.aws.amazon.com/redshift/latest/dg/c_SQL_functions_leader_node_only.html>.
  *WLM query monitoring rules*: Serverless's `max_query_execution_time` is the query-execution-time
  metric, and past it *"Amazon Redshift Serverless stops the query"*; the page says nothing about
  leader-node queries or superusers:
  <https://docs.aws.amazon.com/redshift/latest/dg/cm-c-wlm-query-monitoring-rules.html>.

- **Redshift Serverless — the actions, resources and condition keys (read 2026-10-18, for
  [Stage 6h](plan/stages/stage-06h-redshift-connection.md) 5.3's simulation).** `UpdateWorkgroup` and
  `GetCredentials` take the `workgroup` resource type, whose ARN carries the workgroup id;
  `DeleteUsageLimit` and `UpdateUsageLimit` take none, and the service defines no usage-limit resource
  type, so a policy names them on `*`:
  <https://docs.aws.amazon.com/service-authorization/latest/reference/list_redshift-serverless.html>.

- **Redshift Data API — the actions, resources and condition keys (read 2026-11-22, for
  [Stage 19](plan/stages/stage-19-smus-native-data-product.md)'s step 6, `SUP-460`).** `ListDatabases`,
  `ListSchemas`, `ListTables` and `DescribeTable` require the `cluster` or the `workgroup` resource type,
  whose ARN carries the workgroup id; `ExecuteStatement` and `BatchExecuteStatement` take either, with
  `redshift-data:glue-catalog-arn` and `redshift-data:session-owner-iam-userid` among their condition keys;
  `DescribeStatement` and `GetStatementResult` take none, under `redshift-data:statement-owner-iam-userid`:
  <https://docs.aws.amazon.com/service-authorization/latest/reference/list_amazonredshiftdataapi.html>.
  DataZone's page on creating a Redshift data source names no IAM action, only the secret user's `SELECT`
  on the tables, the datashare grants for managed subscriptions and the secret's two tags:
  <https://docs.aws.amazon.com/datazone/latest/userguide/create-redshift-data-source.html>.

- **SageMaker Unified Studio — connecting to an existing Redshift resource (read 2026-09-19, for
  [Stage 6h](plan/stages/stage-06h-redshift-connection.md)).** The same-account path is three steps and the
  tags are the first layer: the admin *"adds 1 of the following tags to the Amazon Redshift cluster or workgroup
  **and its namespace**"* — `AmazonDataZoneProject={{projectID}}` for one project, or
  `for-use-with-all-datazone-projects=true` *"to allow all Amazon SageMaker Unified Studio projects in this
  account to access it"* (the wide form this estate refuses). *"If you want to query the Amazon Redshift
  resources using JupyterLab within Amazon SageMaker Unified Studio, the Amazon Redshift resource must use the
  same VPC as the Amazon SageMaker Unified Studio project"*, while *"You can still query using the Data page of
  your project if you are using different VPCs"* — the two doors, and the reason D40's governed class is
  unreachable from a Sandbox notebook by construction. The **cross-account** path needs an access role trusted
  by the project role under `sts:ExternalId = <project-id>`, `sts:SetSourceIdentity` and `sts:TagSession`, a
  `RedshiftDbUser={{Username}}` tag *"\[which\] determines the federated database user"* when IAM credentials
  are used instead of a secret, and a sample policy carrying `sqlworkbench:*` on `*`:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/compute-prerequisite-redshift.html>.
  The portal flow is *Compute → Data warehouse → Add compute → Connect to existing compute resources*; in the
  same account the compute comes *"from a dropdown menu"*; *"The credential type must be one of the following
  options: Username and password, IAM credentials, AWS Secrets Manager"*; and *"Using a username and password
  enables Amazon SageMaker Unified Studio to display more information for a resource"* — the cost of choosing
  IAM credentials:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/adding-a-existing-compute-connection.html>.

- **The Terraform surface for a Redshift Serverless warehouse (read 2026-09-19).**
  `aws_redshiftserverless_namespace` carries `manage_admin_password`, `admin_password_secret_kms_key_id`,
  `kms_key_id`, `log_exports`, `iam_roles` and `default_iam_role_arn`, and exports
  `admin_password_secret_arn` — so no password has to exist in state:
  <https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/redshiftserverless_namespace>.
  `aws_redshiftserverless_workgroup` carries `base_capacity`, `max_capacity`, `price_performance_target`,
  `config_parameter`, `enhanced_vpc_routing`, `publicly_accessible`, `subnet_ids` and `security_group_ids`.
  **Its page says `subnet_ids` "must contain at least three subnets spanning three Availability Zones" while
  the service documentation says two without EVR — and the provider's own code validates neither**: the
  attribute is a plain `Optional`+`Computed` `TypeSet` with no validator
  (`internal/service/redshiftserverless/workgroup.go`, read the same day). Only an apply settles it, which is
  [Stage 5b](plan/stages/stage-05b-redshift-serverless.md) 0.1:
  <https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/redshiftserverless_workgroup>.
  `aws_redshiftserverless_usage_limit` takes `usage_type` (`serverless-compute` or
  `cross-region-datasharing`), `amount` in RPU-hours, `period` (`daily`/`weekly`/`monthly`, default monthly)
  and `breach_action` (`log`, `emit-metric`, `deactivate`; **default `log`**, which is why it is set
  explicitly):
  <https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/redshiftserverless_usage_limit>.
  `aws_glue_catalog` carries a `federated_catalog` block — and `create_database_default_permissions`, the same
  `IAMAllowedPrincipals` hazard `aws_lakeformation_data_lake_settings` has, one level up
  ([Stage 9](plan/stages/stage-09-deployment-targets.md) 9.5):
  <https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/glue_catalog>.

- **The workgroup parameter `enable_large_strings_opt_in` and the provider versions it breaks (read
  2026-10-11).** AWS's behaviour-changes page: SUPER holds individual strings up to 16,000,000 bytes from
  patch 206, opted into with `enable_large_strings_opt_in = Yes`; `No` keeps the 65,535-byte behaviour:
  <https://docs.aws.amazon.com/redshift/latest/mgmt/behavior-changes.html#super-large-strings-patch206>.
  HashiCorp's notice: the service rolled the key back and re-introduces it on 2026-10-13, and
  `aws_redshiftserverless_workgroup` needs provider 6.66.0 or later:
  <https://github.com/hashicorp/terraform-provider-aws/issues/50257>. The bug, with the perpetual diff,
  the `UpdateWorkgroup` `ValidationException` and the allow-list refusal:
  <https://github.com/hashicorp/terraform-provider-aws/issues/49939>. The fix in 6.66.0 (state keeps only
  the declared keys, allow-list removed): <https://github.com/hashicorp/terraform-provider-aws/pull/49986>.
  6.68.0's follow-up for a workgroup with no `config_parameter` block:
  <https://github.com/hashicorp/terraform-provider-aws/pull/50255>.
  `awscc_datazone_connection` takes `redshift_properties` (`storage.workgroup_name`, `database_name`, `host`,
  `port`, `credentials` as `secret_arn` **or** `username_password`, and `lineage_sync`) plus
  `enable_trusted_identity_propagation` **per connection** — new information against open question 13's
  premise that TIP is a project-profile setting:
  <https://registry.terraform.io/providers/hashicorp/awscc/latest/docs/resources/datazone_connection>.

- **Lake Formation over Redshift: the federated catalog and the managed datashare (read 2026-09-20, for
  `INT-24` and [Stage 9](plan/stages/stage-09-deployment-targets.md) steps 9.5 and 9.7).** Two mechanisms, both
  governed by Lake Formation, and the reason `INT-24` lists two shapes rather than one.
  *Lake Formation-managed datashares*: *"Using AWS Lake Formation, you can centrally define and enforce
  database, table, column, and row-level access permissions of Amazon Redshift datashares and restrict user
  access to objects within a datashare"*, and *"You can also use tags in Lake Formation to configure permissions
  on Lake Formation resources"* — so **LF-TBAC is offered here**, where DataZone's Glue-asset path refuses it.
  *"Amazon Redshift currently supports data sharing through Lake Formation when sharing within the same account
  or across accounts. Cross-Region sharing is currently not supported."* The chain: the producer grants usage to
  a Lake Formation account and authorizes it; the Lake Formation administrator registers the datashare
  (`lakeformation register-resource`, *"This is a mandatory step"*) and creates a **federated database** in the
  Glue Data Catalog; the Redshift consumer administrator creates an external database from the Glue database ARN
  and grants usage to *"database users authenticated with IAM credentials"*. Two asymmetries to carry: when the
  producer revokes, deauthorizes or deletes, *"the associated permissions and objects in Lake Formation are not
  automatically deleted"*; and *"Users created from the `CREATE USER` command cannot access objects in datashare
  that have been shared to Lake Formation"* — only *"users with access to both Redshift and Lake Formation"*
  can: <https://docs.aws.amazon.com/redshift/latest/dg/lf_datashare_overview.html> and
  <https://docs.aws.amazon.com/lake-formation/latest/dg/data-sharing-redshift.html>.
  *Federated catalogs over a namespace*, and **the resource nobody chose**: enabling *"Access this catalog from
  Iceberg compatible engines"* is what lets Athena and EMR read the namespace, and *"To enable these query
  engines to read and write to Amazon Redshift namespaces, AWS Glue creates a managed Amazon Redshift cluster
  with the compute and storage resources required to perform read and write operations without impacting Amazon
  Redshift data warehouse workloads"* — a **cluster**, unpriced, read **and** write, and *"By default, the data
  in the Amazon Redshift cluster is encrypted using an AWS managed key"* unless a customer managed key with
  *"additional custom managed key policy"* is supplied. *"You don't need to enable data lake access to access
  the federated catalogs using Amazon Redshift."* The mapping is `catalogid.dbName.schema.table`:
  <https://docs.aws.amazon.com/lake-formation/latest/dg/create-ns-catalog.html>.

- **Redshift `CREATE SCHEMA`, ownership and the schema quota (read 2026-09-20, for
  [Stage 6h](plan/stages/stage-06h-redshift-connection.md) step 1.3).** The statement is
  `CREATE SCHEMA [IF NOT EXISTS] name [AUTHORIZATION username] [QUOTA {n [MB|GB|TB] | UNLIMITED}]`, and it is
  what makes *"creates tables freely inside that project's own schema"* both true and bounded. `AUTHORIZATION`
  *"gives ownership to a specified user"*. `QUOTA` is *"the maximum amount of disk space that the specified
  schema can use… all permanent tables, materialized views under the specified schema, and duplicate copies of
  all tables with ALL distribution"*, excluding temporary tables. **The default is unbounded:** *"When you
  create a schema without defining a quota, the schema has an unlimited quota."* *"You must be a database
  superuser to set and change a schema quota"*, while *"a user that is not a superuser but that has CREATE
  SCHEMA permission can create a schema with a defined quota"* — so a project cannot raise its own ceiling.
  Enforcement is at commit: *"Amazon Redshift checks each transaction for quota violations before committing
  the transaction."* Reclaiming space is not automatic — *"A DELETE statement deletes data from a table and
  disk space is freed up only when `VACUUM` runs"*, which at 4 base RPUs is the plain `VACUUM` command, vacuum
  boost being unavailable below 8. The two instruments are `SVV_SCHEMA_QUOTA_STATE` (the configured quotas) and
  `STL_SCHEMA_QUOTA_VIOLATIONS` (the records where they were exceeded). The schema name *"can't be `PUBLIC`"*:
  <https://docs.aws.amazon.com/redshift/latest/dg/r_CREATE_SCHEMA.html>.

- **The Redshift Serverless free trial, and the workgroup/namespace lifecycle (read 2026-09-20, for
  [Stage 5b](plan/stages/stage-05b-redshift-serverless.md) steps 0.3a and 1.9).** The trial is *"$300 credit,
  which can be used within 90 days of sign-up toward your compute and usage"*, and *"You are eligible for the
  free trial if your account has not used Redshift Serverless yet"* — **per account, not per organization**.
  *"Sign-up"* is not defined on the page, which is why the credit balance is read before and after the first
  apply rather than paraphrased: <https://aws.amazon.com/redshift/free-trial/>. The billing page adds the trap:
  *"If you participate in the free trial, you can view the free trial credit balance in the Redshift console, and
  check free trial usage in the `SYS_SERVERLESS_USAGE` system view. Note that billing details for free trial
  usage does not appear in the billing console. You can only view usage in the billing console after the free
  trial ends."*
  **On the lifecycle:** `delete-workgroup` takes a workgroup name and nothing else, while `delete-namespace`
  offers `--final-snapshot-name`/`--final-snapshot-retention-period` — two separate operations on two separate
  objects, which is what lets the compute be `[E]` while the data stays `[P]`. **There is no pause or stop
  operation for a serverless workgroup** in `aws redshift-serverless help` (read the same day): the verbs are
  create, update, delete and get. The `AmazonRedshift` offer file carries exactly three serverless meters —
  `ServerlessUsage` (RPU-Hr), `RMS:Serverless` (GB-Mo) and `PaidUniqueSnapshots:Serverless` (GB-Mo) — and **no
  endpoint-hour SKU**, so an idle workgroup's VPC attachment is not separately metered in any price list this
  project can read.
- **Where the free trial is read (read 2026-10-17, for [Stage 5b](plan/stages/stage-05b-redshift-serverless.md)
  verification xiii).** The Redshift Serverless console's Serverless dashboard has a **Free trial** section that
  *"shows the free trial credits remaining in your AWS account"*, covering compute, storage and snapshots; the
  user read it there the same day: <https://docs.aws.amazon.com/redshift/latest/mgmt/serverless-console.html>.

- Querying Apache Iceberg tables with Athena: <https://docs.aws.amazon.com/athena/latest/ug/querying-iceberg.html>.

- Renaming an Iceberg table with Athena, and managing Iceberg tables (read 2026-11-21, for Stage 20 2.5's table swap): neither page names a permission or says how a rename is carried out, which the trail shows as a create and a delete after Glue's Iceberg REST endpoint refuses `renameTable` (`SUP-400`): <https://docs.aws.amazon.com/athena/latest/ug/querying-iceberg-alter-table-rename.html> and <https://docs.aws.amazon.com/athena/latest/ug/querying-iceberg-managing-tables.html>. Glue's Iceberg REST pages, read again the same day, the connection page listing the endpoint's operations without `RenameTable`: <https://docs.aws.amazon.com/glue/latest/dg/iceberg-rest-apis.html> and <https://docs.aws.amazon.com/glue/latest/dg/connect-glu-iceberg-rest.html>.

- Iceberg table maintenance with Athena (`OPTIMIZE`, `VACUUM` — compaction and snapshot expiration): <https://docs.aws.amazon.com/athena/latest/ug/querying-iceberg-data-optimization.html>.

- Amazon S3 Tables (managed Iceberg with automatic maintenance — the AWS-native alternative to hand-rolled Iceberg buckets): <https://aws.amazon.com/s3/features/tables/>.

- Athena workgroup settings, including `EnforceWorkGroupConfiguration` — the console calls it "override client-side settings"; the control that makes D19's enforced results zone a boundary rather than a suggestion (one location per workgroup, so `results/` is per-persona; first applied at Stage 5a pass 4b in both consumers): <https://docs.aws.amazon.com/athena/latest/ug/workgroups-settings.html>.

- Specifying an Athena query result location using a workgroup (and the CTAS `external_location` conflict it causes): <https://docs.aws.amazon.com/athena/latest/ug/query-results-specify-location-workgroup.html>.

- AWS Lake Formation cross-account permissions: <https://docs.aws.amazon.com/lake-formation/latest/dg/cross-account-permissions.html>.

- Lake Formation cross-account sharing prerequisites (the grantor needs `AWSLakeFormationCrossAccountManager`; the target's data lake administrator needs `ram:AcceptResourceShareInvitation` and `ram:EnableSharingWithAwsOrganization`): <https://docs.aws.amazon.com/lake-formation/latest/dg/cross-account-prereqs.html>.

- Updating Lake Formation cross-account data sharing version settings (version 3 or above is required to share with an Organization or an OU, and it is what removes the per-share RAM invitation): <https://docs.aws.amazon.com/lake-formation/latest/dg/optimize-ram.html>.

- Lake Formation cross-account data sharing best practices and considerations: <https://docs.aws.amazon.com/lake-formation/latest/dg/cross-account-notes.html>.

- Lake Formation and CloudTrail (read 2026-11-22, for `SUP-416`). The vended session's name, `AWSLF-<version>-<engine code>-<account id>-<suffix>` with `AT` for Athena and the account that requested the credentials, and the consumer's opt-in that gives the owner the principal's ARN: <https://docs.aws.amazon.com/lake-formation/latest/dg/cross-account-logging.html>. The service's CloudTrail page, whose `GetDataAccess` examples carry no audit context: <https://docs.aws.amazon.com/lake-formation/latest/dg/logging-using-cloudtrail.html>. The underlying-data page, which does not mention KMS: <https://docs.aws.amazon.com/lake-formation/latest/dg/access-control-underlying-data.html>.

- Lake Formation hybrid access mode (the documented exception in D13): <https://docs.aws.amazon.com/lake-formation/latest/dg/hybrid-access-mode.html>.

- Granting Lake Formation data location permissions (read 2026-12-04, for
  [Stage 19](plan/stages/stage-19-smus-native-data-product.md) xiv): they *"enable principals to create and
  alter Data Catalog resources that point to designated registered Amazon S3 locations"*, and a grant needs the
  location registered first: <https://docs.aws.amazon.com/lake-formation/latest/dg/granting-location-permissions.html>.
  The page on data location permissions,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/data-location-permissions.html>, served no text to the
  fetch that day.

- Implicit Lake Formation permissions (read 2026-12-04, for Stage 19 xiv): a table's creator has *"all
  permissions on tables that they create"*, and a database's creator none on tables others create in it:
  <https://docs.aws.amazon.com/lake-formation/latest/dg/implicit-permissions.html>.

- The actions, resources and condition keys of AWS Lake Formation, the machine-readable copy (read
  2026-11-22, for [Stage 6f](plan/stages/stage-06f-data-governance.md) 11.12's residue): no resource type,
  one condition key (`lakeformation:EnabledOnlyForMetaDataAccess`), and `DeregisterResource`,
  `RegisterResource` and `UpdateResource` with neither, so an SCP carve-out on deregistration can name a
  principal and never a location: <https://servicereference.us-east-1.amazonaws.com/v1/lakeformation/lakeformation.json>.

- Lake Formation tag-based access control — best practices and considerations (LF-Tag creators and delegation, expression grants, cross-account LF-TBAC prerequisites, the limits; read 2026-08-17 for the Stage 5a governance review): <https://docs.aws.amazon.com/lake-formation/latest/dg/lf-tag-considerations.html>.

- LF-Tag permissions — the grants that let a persona tag rather than read (Stage 5a pass 2, the
  governance manager's own grants; read 2026-08-19 from the rendered pages). The permissions grantable
  on an LF-Tag itself are `ASSOCIATE`, `ALTER` and `DROP`; a principal holding `ASSOCIATE` may assign
  that tag to a Data Catalog resource, and granting `ASSOCIATE` implicitly grants `DESCRIBE`; the
  permissions are themselves grantable, so only a data lake administrator can grant them until it
  delegates with the grant option. The LF-TBAC considerations page adds: *"You need to have `Grant
  with LF-Tag expressions` permission to grant data permissions on Data Catalog resources by using the
  LF-TBAC method. The data lake administrator and the LF-Tag creator implicitly receive this
  permission"* — so a persona holding only `ASSOCIATE` on the tags and `DESCRIBE` on the catalog,
  which is what the governance manager holds, can tag and cannot grant (decision 5). One ambiguity is
  Stage 6's: the same sentence gives the implicit permission to the LF-Tag *creator*, and the
  persona's IAM half carries `lakeformation:CreateLFTag`; whether that makes it a creator for tags it
  did not create is stated nowhere, and only a real governance-manager session answers it. These
  pages are JavaScript-rendered and return no body to a plain fetcher; a rendering browser reads them:
  <https://docs.aws.amazon.com/lake-formation/latest/dg/TBAC-granting-tags.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/TBAC-security.html> and the permissions
  reference <https://docs.aws.amazon.com/lake-formation/latest/dg/lf-permissions-reference.html>.

- Cross-account LF-TBAC sharing — the two statements Stage 5a pass 3 is built on (read 2026-08-19, for
  step 7). The grant option is an imperative: *"Because the data lake administrator must grant
  permissions on shared resources to the principals in the grantee account, you must always grant
  cross-account permissions with the grant option"* — a cross-account grant lands on the account, and
  nothing inside it can use the share until that account's own data lake administrator passes it on.
  The receiving side, with the worked LF-Tag example, is on the regranting page; the bound is on the
  considerations page: a resource shared with an account may be granted only to principals in that
  account, never onward to another account, to an organization, or to `IAMAllowedPrincipals`. The
  Data Catalog resource-policy prerequisite is conditional: the `glue:ShareResource` statement is
  needed by an account already sharing through a Glue Data Catalog resource policy (the version 1/2
  path) and "is not required if your account has made no cross-account grants using the AWS Glue Data
  Catalog resource policy". Measured in Data Governance the same day: `glue:GetResourcePolicy` →
  `EntityNotFoundException`, so no policy is written:
  <https://docs.aws.amazon.com/lake-formation/latest/dg/cross-account-TBAC.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/regranting-shared-resources.html>.

- Lake Formation resource links and the permissions on them (read 2026-12-03, for Stage 9 step 2 and
  Stage 6b step 2.4): only a link's creator sees it until `DESCRIBE` is granted on it; a grant on a link
  grants nothing on its target; deleting a link drops no shared resource, and dropping a shared resource
  deletes no link; neither page says what becomes of a grant on a link when the link or the share goes,
  or of a grant to a deleted principal:
  <https://docs.aws.amazon.com/lake-formation/latest/dg/resource-links-about.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/granting-link-permissions.html>.

- What the consumer side of a share requires (read 2026-08-19, the Prerequisites and LF-TBAC pages):
  *"at least one user in the consumer account must be a data lake administrator to view shared
  resources"*, and *"other principals can't access shared resources until the data lake administrator
  grants them permissions"*. Each Interactive account therefore owes a `DataLakeSettings` of its own
  before a link can resolve, with the two hazards the producer side met: the `Parameters` map a
  settings apply replaces wholesale (INT-11) and the `Create*DefaultPermissions` that must be cleared
  before the first local database exists (Lesson 27).

- Lake Formation attribute-based access control (read 2026-09-12): a grant to
  `<account-id>:IAMPrincipals` carries a Cedar condition expression, and only principals whose
  attributes satisfy it receive the permissions; the page's example reads `context.iam.principalTags`.
  SMUS writes this shape on its own, conditioned on `context.datazone.projectId == "<project-id>"`, to
  `IAMPrincipals` and to `arn:aws:identitystore:::user/*` (CloudTrail `BatchGrantPermissions` by
  `awsds-sandbox-smus-provisioning`, 2026-08-23 and 2026-09-12). The page does not describe the
  `context.datazone` namespace:
  <https://docs.aws.amazon.com/lake-formation/latest/dg/abac-granting-permissions.html>.

- Lake Formation grant evaluation (read 2026-09-15, for `GOVERNANCE.md` §Access control). The
  metadata-permissions page names two grant methods, named resource and LF-TBAC, says an LF-Tag policy
  applies to every catalog resource associated with its tag values, and that Lake Formation *"evaluates
  permissions as a union of all the policies for that user"*: its example adds columns granted by name
  to columns granted by LF-Tag on one table, data filters and rows included. Table creators receive all
  permissions on the tables they create:
  <https://docs.aws.amazon.com/lake-formation/latest/dg/metadata-permissions.html>. The overview page
  describes the model as DBMS-style grant and revoke, and a request succeeds only after passing both the
  IAM and the Lake Formation check. Neither page describes a deny grant:
  <https://docs.aws.amazon.com/lake-formation/latest/dg/lf-permissions-overview.html>.

- AWS data governance framing — the curate/understand/protect triad (read 2026-08-17; the "curate" third is the one this plan has no owner for): <https://aws.amazon.com/what-is/data-governance/>.

- AWS Well-Architected Data Analytics Lens (design principles: least privilege for analytics users, classify data, govern data changes): <https://docs.aws.amazon.com/wellarchitected/latest/analytics-lens/analytics-lens.html>. Machine Learning Lens, data-protection section (non-production environments get restricted or anonymized datasets — the row the Sandbox share deviates from): <https://docs.aws.amazon.com/wellarchitected/latest/machine-learning-lens/data-protection.html>.

- Implementing data governance on AWS — automation, tagging and lifecycle (AWS Security Blog, part 2; classification-driven controls and tag-driven lifecycle, read 2026-08-17): <https://aws.amazon.com/blogs/security/implementing-data-governance-on-aws-automation-tagging-and-lifecycle-strategy-part-2/>.

- Data classification whitepaper (using AWS Cloud to support data classification): <https://docs.aws.amazon.com/whitepapers/latest/data-classification/using-aws-cloud-to-support-data-classification.html>.

- Lake Formation data filtering and cell-level security — data cells filters (a per-table object:
  column include/exclude list + a PartiQL row expression), granted with `SELECT` and applying to reads
  only; the mechanism behind Stage 11 step 2:
  <https://docs.aws.amazon.com/lake-formation/latest/dg/data-filtering.html>.

- Lake Formation data filtering limitations (read 2026-10-18, for Stage 11 2.1a/2.1b and decision 12): a
  column filter granted with the grant option takes an include list; an all-rows grant prevails over
  every row filter; a row filter granted to an account and regranted inside it intersects with the
  principal's own; no cell-level security on resource links; 100 filters per principal per table:
  <https://docs.aws.amazon.com/lake-formation/latest/dg/data-filtering-notes.html>. PartiQL in row filter
  expressions, whose type list has no `DATE` and which calls a row filter on a table containing an
  unsupported type an error: <https://docs.aws.amazon.com/lake-formation/latest/dg/partiql-support.html>.
  The four `lakeformation:` actions listed for querying a table with cell-level filtering:
  <https://docs.aws.amazon.com/lake-formation/latest/dg/row-filtering-prereqs.html>.

- Lake Formation row-level security policies (read 2026-10-20, for Stage 11 decision 12): a named
  predicate over declared columns, attached to a table or an LF-Tag expression for a principal, under an
  optional condition on IAM attributes (Identity Center attributes are not supported), or as the table's
  default; an attachment scopes down `SELECT` from any grant, and `ALL` or `SUPER_USER` escapes it;
  attachments in one account combine as a union, a data cells filter's rows included, and across a share
  the producer's and the consumer's intersect; reads only, no column filtering; AWS recommends it over
  data cells filters for rows, and warns that a tag-based attachment stops applying when its tag leaves
  the table: <https://docs.aws.amazon.com/lake-formation/latest/dg/rls-policies.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/rls-policies-about.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/rls-policies-managing.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/rls-policies-granting.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/rls-policies-cross-account.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/rls-policies-sql-support.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/rls-policies-best-practices.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/rls-policies-limitations.html>. The data filtering
  limitations page and the filtered-query page, read again the same day: an all-rows filter expression
  still prevails over every other, and the four actions are the same. The API Reference has no page for
  the operations yet, `API_AttachRLSPolicy.html` redirecting to its index:
  <https://docs.aws.amazon.com/lake-formation/latest/APIReference/API_AttachRLSPolicy.html>; botocore's
  model carries the eight:
  <https://github.com/boto/botocore/blob/develop/botocore/data/lakeformation/2017-03-31/service-2.json>.
  Neither provider carries RLS, at `aws` 6.69.1 and `awscc` 1.106.0 nor in either changelog's unreleased
  section: <https://github.com/hashicorp/terraform-provider-aws/blob/main/CHANGELOG.md>,
  <https://github.com/hashicorp/terraform-provider-awscc/blob/main/CHANGELOG.md>; nor does CloudFormation's
  list of Lake Formation types:
  <https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/AWS_LakeFormation.html>. The
  developer guide's document history ends at 2025-04-17 and dates no RLS change:
  <https://docs.aws.amazon.com/lake-formation/latest/dg/doc-history.html>.

- Amazon S3 Bucket Keys (KMS cost reduction; re-read 2026-10-20 for Stage 9 decision 1 and D31: with a
  Bucket Key the KMS encryption context is the bucket ARN, so a key or IAM policy that names an object
  ARN stops matching): <https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-key.html>.

- Amazon S3 Object Lock (immutable log archive): <https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html>.

- `AWSGlueServiceRole` (read 2026-10-16): v5's EC2 statements, the describes, the network interfaces and
  the `aws-glue-service-resource` tag, which `awsds-prod-job-exec` copies without the policy's S3 and IAM
  reads (Stage 9 step 3.1):
  <https://docs.aws.amazon.com/aws-managed-policy/latest/reference/AWSGlueServiceRole.html>.

- Read 2026-10-18 for `docs/plan/upstream-releases.md`: Redshift's system table integration with S3
  Tables, its announcement and its guide: <https://aws.amazon.com/about-aws/whats-new/2026/08/redshift-long-term-system-table-retention/>,
  <https://docs.aws.amazon.com/redshift/latest/mgmt/system-table-s3-tables.html>; Glue 6.0's
  announcement: <https://aws.amazon.com/about-aws/whats-new/2026/08/aws-glue-6-0-price-reduction-iceberg-v3>;
  the offer files behind `docs/PRICING.md` §5's Glue 6.0 and S3 Tables rows, in both Regions:
  <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSGlue/current/us-west-2/index.json>,
  <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSGlue/current/sa-east-1/index.json>,
  <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonS3/current/us-west-2/index.json>,
  <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonS3/current/sa-east-1/index.json>;
  Lake Formation's row-level security operations in botocore's model:
  <https://github.com/boto/botocore/blob/develop/botocore/data/lakeformation/2017-03-31/service-2.json>.

- Read 2026-11-13 for `docs/plan/upstream-releases.md`: Lake Formation's user-defined function and
  `AnyResource` shapes in botocore's model at `1.44.2`, against `1.43.122`:
  <https://github.com/boto/botocore/blob/1.44.2/botocore/data/lakeformation/2017-03-31/service-2.json>;
  Athena's system tables, the announcement and the guide:
  <https://aws.amazon.com/about-aws/whats-new/2026/11/athena-system-tables/>,
  <https://docs.aws.amazon.com/athena/latest/ug/athena-system-tables.html>; Glue Data Catalog federation with an
  external catalog's vended credentials, and Glue's 100 SaaS connectors:
  <https://aws.amazon.com/about-aws/whats-new/2026/11/glue-catalog-vended-credentials-iceberg/>,
  <https://aws.amazon.com/about-aws/whats-new/2026/11/aws-glue-adds-100-new-native-connectors/>; AWS Sign-In's
  OAuth token exchange, the announcement and the guide's overview, which names the IAM identity provider and
  the role trust policy an exchange is validated against:
  <https://aws.amazon.com/about-aws/whats-new/2026/11/aws-signin-token-exchange/>,
  <https://docs.aws.amazon.com/signin/latest/userguide/oauth-sign-in-overview.html>; Redshift's SUPER strings of
  up to 16 million bytes:
  <https://aws.amazon.com/about-aws/whats-new/2026/11/amazon-redshift-expands-super-to-16-million-bytes/>.

- **Lake Formation-managed datashares, the step pages (read 2026-10-24, for [Stage 9](plan/stages/stage-09-deployment-targets.md)
  step 9.5 and its decision 14).** The producer creates the share, adds the schema, sets `INCLUDENEW` and
  grants usage to an account `VIA DATA CATALOG`, then authorizes `DataCatalog/<account>`; that account's
  Lake Formation administrator associates the share with its catalog, registers it with
  `register-resource` (no role), creates a federated database (`ConnectionName` `aws:redshift`) with
  `CreateTableDefaultPermissions` empty, and grants on the database, its tables and columns, never a write;
  a Redshift consumer mounts it with `CREATE DATABASE … FROM ARN '<database ARN>' WITH DATA CATALOG SCHEMA`
  and reads with `SELECT` alone. An LF-Tag created in one account cannot be put on a resource shared from
  another, a receiving account cannot pass a share on, and AWS's own example spans three accounts
  (producer, a central account that registers and grants, the consumer). The pages say nothing of a
  Serverless producer with no workgroup, and one page's sentence that `CREATE USER` users cannot read
  meets two blogs whose `IAMR:` users do:
  <https://docs.aws.amazon.com/redshift/latest/dg/lake-formation-getting-started-producer.html>,
  <https://docs.aws.amazon.com/redshift/latest/dg/lake-formation-getting-started-consumer.html>,
  <https://docs.aws.amazon.com/redshift/latest/dg/lake-formation-considerations.html>,
  <https://docs.aws.amazon.com/redshift/latest/dg/r_ALTER_DATASHARE.html>,
  <https://docs.aws.amazon.com/redshift/latest/dg/r_CREATE_DATABASE.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/redshift-ds-prereqs.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/setup-ds-perms.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/notes-rs-datashare.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/lf-tag-considerations.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/cross-account-notes.html>,
  <https://aws.amazon.com/blogs/big-data/centrally-manage-access-and-permissions-for-amazon-redshift-data-sharing-with-aws-lake-formation/>
  and
  <https://aws.amazon.com/blogs/big-data/implement-tag-based-access-control-for-your-data-lake-and-amazon-redshift-data-sharing-with-aws-lake-formation/>.

- AWS Glue's JDBC connections (read 2026-10-24, for Stage 9 step 9.4's warehouse load): Glue provides the JDBC libraries to its Spark jobs, and the Amazon Redshift driver it supports is `redshift-jdbc42-2.1.0.29` for Glue 5.0 and 5.1 and `2.1.0.16` for 4.0; Glue 6.0 has no row: <https://docs.aws.amazon.com/glue/latest/dg/aws-glue-programming-etl-connect-jdbc-home.html>.

- The Glue `Table` type's `IsRegisteredWithLakeFormation` (read 2026-11-14, for `SUP-364`): an optional
  Boolean, whether the table is registered with Lake Formation; none of the four pages says which call
  fills it, and no request parameter of `GetTables` or `GetTableVersions` is described as computing it:
  <https://docs.aws.amazon.com/glue/latest/webapi/API_Table.html>,
  <https://docs.aws.amazon.com/glue/latest/webapi/API_GetTable.html>,
  <https://docs.aws.amazon.com/glue/latest/webapi/API_GetTables.html> and
  <https://docs.aws.amazon.com/glue/latest/webapi/API_GetTableVersions.html>.

- **What the Glue Data Catalog holds, and Redshift data read by other engines (read 2026-11-17, for
  [Stage 21](plan/stages/stage-21-redshift-s3-data-products.md) questions 1, 4 and 6).** Tables over S3 in Avro, CSV,
  JSON, XML, Parquet and ORC, or in Iceberg (*"Specify creating a standard AWS Glue table, or a table in
  Apache Iceberg format."*): <https://docs.aws.amazon.com/glue/latest/dg/tables-described.html>. The crawlers'
  built-in classifiers, no image format among them:
  <https://docs.aws.amazon.com/glue/latest/dg/add-classifier.html>. Glue for Spark's formats, and Delta Lake,
  Hudi and Iceberg from Glue 3.0:
  <https://docs.aws.amazon.com/glue/latest/dg/aws-glue-programming-etl-format.html>,
  <https://docs.aws.amazon.com/glue/latest/dg/aws-glue-programming-etl-datalake-native-frameworks.html>,
  <https://docs.aws.amazon.com/glue/latest/dg/aws-glue-programming-etl-format-iceberg.html>,
  <https://docs.aws.amazon.com/glue/latest/dg/aws-glue-programming-etl-format-delta-lake.html> and
  <https://docs.aws.amazon.com/glue/latest/dg/aws-glue-programming-etl-format-hudi.html>. Data Catalog views,
  which *"support multiple SQL query engines"*:
  <https://docs.aws.amazon.com/glue/latest/dg/catalog-views.html>. The catalogs beside the default one and the
  connections to external systems:
  <https://docs.aws.amazon.com/lake-formation/latest/dg/bring-your-data-overview.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/federated-catalog-data-connection.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/catalog-federation.html>,
  <https://docs.aws.amazon.com/athena/latest/ug/gdc-register.html>,
  <https://docs.aws.amazon.com/athena/latest/ug/gdc-register-s3-table-bucket-cat.html>,
  <https://docs.aws.amazon.com/athena/latest/ug/gdc-register-rs.html> and
  <https://docs.aws.amazon.com/athena/latest/ug/register-connection-as-gdc.html>. A namespace registered as a
  federated catalog, read by Redshift with no switch (*"You don't need to enable data lake access to access
  the federated catalogs using Amazon Redshift."*) and by other engines through data lake access, *"AWS Glue
  creates a managed Amazon Redshift cluster"*; its prerequisites, the data transfer role among them; its
  queries and limits:
  <https://docs.aws.amazon.com/lake-formation/latest/dg/managing-namespaces-datacatalog.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/create-ns-catalog.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/redshift-ns-prereqs.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/query-redshift-fed-catalog.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/notes-ns-catalog.html>,
  <https://docs.aws.amazon.com/redshift/latest/mgmt/serverless_datasharing-register-namespace.html> and
  <https://docs.aws.amazon.com/redshift/latest/dg/iceberg-integration-register.html>. An RMS catalog, served
  by *"an Amazon Redshift managed serverless-workgroup"*, its tables reached only through the Iceberg REST
  catalog's extension endpoint:
  <https://docs.aws.amazon.com/lake-formation/latest/dg/create-rms-catalog.html>,
  <https://docs.aws.amazon.com/glue/latest/dg/iceberg-rest-apis.html> and
  <https://docs.aws.amazon.com/glue/latest/dg/connect-glu-iceberg-rest.html>. The datashare's road, read
  again: <https://docs.aws.amazon.com/lake-formation/latest/dg/data-sharing-redshift.html>. Lake Formation's
  page on accessing catalogs returned a client error as `.md`, and as `.html` the guide's title alone:
  <https://docs.aws.amazon.com/lake-formation/latest/dg/access-catalogs.html>. AWS Glue's pricing page on the
  managed workgroup, *"a service-managed Amazon Redshift Serverless workgroup is used for compute resources"*
  at *"standard Amazon Redshift Serverless rates"*, read beside Redshift's and the lakehouse's:
  <https://aws.amazon.com/glue/pricing/>, <https://aws.amazon.com/redshift/pricing/> and
  <https://aws.amazon.com/sagemaker/lakehouse/pricing/>. S3 Metadata's object metadata in *"read-only, fully
  managed Apache Iceberg tables"*:
  <https://docs.aws.amazon.com/AmazonS3/latest/userguide/metadata-tables-overview.html>.
- **The federated catalog read again, and Athena and Spark over the Glue Iceberg REST catalog (read
  2026-11-24, for [Stage 21](plan/stages/stage-21-redshift-s3-data-products.md) pass 8 and decision 5).**
  Read in their `.md` form where one exists. A Lake Formation-managed datashare, *"Athena doesn't support
  querying Amazon Redshift datashares managed by Lake Formation."*:
  <https://docs.aws.amazon.com/lake-formation/latest/dg/notes-rs-datashare.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/data-sharing-redshift.html>,
  <https://docs.aws.amazon.com/redshift/latest/dg/lf_datashare_overview.html> and
  <https://docs.aws.amazon.com/redshift/latest/dg/lake-formation-considerations.html>. The namespace as a
  federated catalog: its read-only administrator for `AWSServiceRoleForRedshift`, its roles table, its creation
  for *"Apache Iceberg compatible analytical engines such as Athena and Apache Spark on Amazon EMR"*, its
  queries and its notes (*"RMS tables are accessible only from the extension endpoint in AWS Glue Iceberg REST
  Catalog."*, no DDL from the engines, no sharing at the catalog's level):
  <https://docs.aws.amazon.com/lake-formation/latest/dg/redshift-ns-prereqs.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/managing-namespaces-datacatalog.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/create-ns-catalog.html>,
  <https://docs.aws.amazon.com/lake-formation/latest/dg/query-redshift-fed-catalog.html> and
  <https://docs.aws.amazon.com/lake-formation/latest/dg/notes-ns-catalog.html>. Redshift's side: the
  registration and its `consumer-identifiers`, and the overview's mount *"in the same AWS Region under the same
  account"*, its isolation-level rule and its Region list, which names no US West (Oregon):
  <https://docs.aws.amazon.com/redshift/latest/mgmt/serverless_datasharing-register-namespace.html>,
  <https://docs.aws.amazon.com/redshift/latest/dg/iceberg-integration-register.html> and
  <https://docs.aws.amazon.com/redshift/latest/dg/iceberg-integration_overview.html>. Redshift's federated
  permissions, *"Access from engines other than Redshift is not supported"*:
  <https://docs.aws.amazon.com/redshift/latest/dg/federated-permissions-considerations.html>,
  <https://docs.aws.amazon.com/redshift/latest/dg/federated-permissions-prereqs.html> and
  <https://docs.aws.amazon.com/redshift/latest/dg/federated-permissions-prereqs-glue.html>. A database's
  isolation level, `database_isolation_level` in `SVV_REDSHIFT_DATABASES`, *"SNAPSHOT isolation is the default
  isolation level when creating provisioned clusters and serverless workgroups"*:
  <https://docs.aws.amazon.com/redshift/latest/dg/r_SVV_REDSHIFT_DATABASES.html>,
  <https://docs.aws.amazon.com/redshift/latest/dg/c_serial_isolation.html> and
  <https://docs.aws.amazon.com/redshift/latest/dg/r_STV_DB_ISOLATION_LEVEL.html>. Athena on a registered
  namespace, *"Athena can read and write data stored in Redshift clusters or serverless namespaces that have been
  registered in the AWS Glue Data Catalog."*: <https://docs.aws.amazon.com/athena/latest/ug/gdc-register-rs.html>.
  Glue's Iceberg REST endpoints, the standard one and the extension one with *"Endpoint :
  https://glue.{{us-east-1}}.amazonaws.com/extensions"*:
  <https://docs.aws.amazon.com/glue/latest/dg/iceberg-rest-apis.html>,
  <https://docs.aws.amazon.com/glue/latest/dg/connect-glu-iceberg-rest.html> and
  <https://docs.aws.amazon.com/glue/latest/dg/connect-glue-iceberg-rest-ext.html>. The lakehouse's
  architecture page and FAQ, *"However, you must have appropriate write permissions on the tables to write data
  to them."*: <https://docs.aws.amazon.com/sagemaker-lakehouse-architecture/latest/userguide/lakehouse-how.html>
  and <https://aws.amazon.com/sagemaker/lakehouse/faqs/>. Two AWS blogs, the Spark settings for Redshift
  managed storage on Glue 5.0 and Amazon EMR 7.5.0, and the cross-account share of a catalog's databases and
  tables, *"We can’t share the entire catalog to external accounts as a catalog-level permission"*:
  <https://aws.amazon.com/blogs/big-data/access-amazon-redshift-managed-storage-tables-through-apache-spark-on-aws-glue-and-amazon-emr-using-amazon-sagemaker-lakehouse/>
  and
  <https://aws.amazon.com/blogs/big-data/configure-cross-account-access-of-amazon-sagemaker-lakehouse-multi-catalog-tables-using-aws-glue-5-0-spark/>.
  Read again 2026-12-04 for 8.6 and 8.12 (`SUP-516`, `SUP-517`): Redshift's overview, the federated catalog's
  queries and both Iceberg REST endpoints' pages.
- **Glue's data quality monitoring of a catalog or a database, SageMaker Unified Studio's *Data profile*** —
  read 2026-11-21 for [`upstream-releases.md`](plan/upstream-releases.md) and [`PRICING.md`](PRICING.md) §5,
  after the user found the *Data profile* menu on a database. The guide's page and the pages on getting
  started, authorization, troubleshooting, the API, encryption and the document history:
  <https://docs.aws.amazon.com/glue/latest/dg/data-quality-catalog-monitoring.html>,
  <https://docs.aws.amazon.com/glue/latest/dg/data-quality-catalog-monitoring-getting-started.html>,
  <https://docs.aws.amazon.com/glue/latest/dg/data-quality-authorization.html>,
  <https://docs.aws.amazon.com/glue/latest/dg/data-quality-catalog-monitoring-troubleshooting.html>,
  <https://docs.aws.amazon.com/glue/latest/dg/aws-glue-api-data-quality-api.html>,
  <https://docs.aws.amazon.com/glue/latest/dg/data-quality-encryption.html>,
  <https://docs.aws.amazon.com/glue/latest/dg/doc-history.html>; SageMaker Unified Studio's release notes and
  its profiling pages: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/release-notes.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/dq-profile-catalogs-databases.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/dq-profile-schedule.html>; What's New:
  <https://aws.amazon.com/about-aws/whats-new/2026/11/glue-catalog-data-quality-monitoring/>; the price, the
  pricing page and the `us-west-2` offer file: <https://aws.amazon.com/glue/pricing/>,
  <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSGlue/current/us-west-2/index.json>; the project
  role's managed policy, Sid `GlueDQVetl`:
  <https://docs.aws.amazon.com/aws-managed-policy/latest/reference/SageMakerStudioProjectUserRolePolicy.html>;
  botocore's changelog: <https://raw.githubusercontent.com/boto/botocore/develop/CHANGELOG.rst>.
- **A Glue interactive session driven by boto3 from a space (read 2026-12-02, for
  [`examples/space-glue-interactive/`](../examples/space-glue-interactive/README.md)).** boto3's Glue
  client, one page per call the example makes, boto3 1.44.17's, the `boto3.amazonaws.com` addresses
  answering 301 to these: <https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/create_session.html>,
  <https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/get_session.html>,
  <https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/run_statement.html>,
  <https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/get_statement.html>,
  <https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/cancel_statement.html> and
  <https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/stop_session.html>. The developer
  guide's interactive sessions API, with each field's limits, 68000 bytes for a statement's code among them:
  <https://docs.aws.amazon.com/glue/latest/dg/aws-glue-api-interactive-sessions.html>. The sessions'
  overview, Livy statements and Spark Connect from Glue 5.1:
  <https://docs.aws.amazon.com/glue/latest/dg/interactive-sessions-overview.html>. The job parameters a
  session's `DefaultArguments` carries, a page that names no `--custom-logGroup-prefix`:
  <https://docs.aws.amazon.com/glue/latest/dg/aws-glue-programming-etl-glue-arguments.html>.
- **Glue 6.1 and the Glue Data Catalog's lineage** — read 2026-12-01 for
  [Stage 20](plan/stages/stage-20-dbt-lineage.md) pass 9, [`upstream-releases.md`](plan/upstream-releases.md)
  and [`catalog.md`](plan/runbooks/catalog.md) §L, on the user's question whether `app-etl`'s lineage reaches
  the SageMaker Catalog on Glue 6.1. What's New:
  <https://aws.amazon.com/about-aws/whats-new/2026/11/aws-glue-61-lower-costs-lineage-iceberg/>,
  <https://aws.amazon.com/about-aws/whats-new/2026/11/aws-glue-data-catalog-lineage/>; the lineage guide, its
  support matrix and the 6.1 migration page: <https://docs.aws.amazon.com/glue/latest/dg/catalog-lineage-what-is.html>,
  <https://docs.aws.amazon.com/glue/latest/dg/catalog-lineage-support-matrix.html>,
  <https://docs.aws.amazon.com/glue/latest/dg/migrating-version-61.html>; the `us-west-2` and `sa-east-1` offer
  files of that day: <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSGlue/current/us-west-2/index.json>,
  <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSGlue/current/sa-east-1/index.json>; IAM's service
  reference for Glue: <https://servicereference.us-east-1.amazonaws.com/v1/glue/glue.json>; botocore's changelog,
  its release list and the 1.44.13 and 1.44.15 wheels, whose Glue and DataZone models were read (`UpdateAssetOwner`
  among them): <https://raw.githubusercontent.com/boto/botocore/develop/CHANGELOG.rst>,
  <https://pypi.org/pypi/botocore/json>, <https://pypi.org/project/botocore/1.44.13/>,
  <https://pypi.org/project/botocore/1.44.15/>; the project role's managed policies, for `glue:PostLineageEvent`:
  <https://docs.aws.amazon.com/aws-managed-policy/latest/reference/SageMakerStudioProjectUserRolePolicy.html>,
  <https://docs.aws.amazon.com/aws-managed-policy/latest/reference/SageMakerStudioProjectRoleMachineLearningPolicy.html>.
- **Redshift's `SYS_CONNECTION_LOG`** — read 2026-12-04 for [`AWS_SUPPLEMENT.md`](AWS_SUPPLEMENT.md)'s
  `SUP-521` and [`redshift.md`](plan/runbooks/redshift.md) §V: the view's columns, `user_name` and
  `auth_method` among them, `application_name` described with no format, and the view visible to superusers
  alone: <https://docs.aws.amazon.com/redshift/latest/dg/SYS_CONNECTION_LOG.html>.

## Containers, CI/CD and orchestration

- Amazon ECR: <https://docs.aws.amazon.com/AmazonECR/latest/userguide/what-is-ecr.html>.

- Amazon ECR pull-through cache (read 2026-09-05; under [D38](plan/decisions/D38-single-egress-hub.md)
  the estate has no route to the internet, and the page's considerations decide whether the cache is
  usable). *"When an image is pulled using the pull through cache rule for the first time a route to
  the internet may be required… if you've configured Amazon ECR to use an interface VPC endpoint using
  AWS PrivateLink then you need to ensure the first pull has a route to the internet. One way to do
  this is to create a public subnet in the same VPC, with an internet gateway"* — a route, which an
  explicit proxy is not; Stage 7 step 5.2 measures it, and the cache is D38's first named
  NAT-contingency candidate. *"For upstream repositories that do not require authentication… the image
  pulls are initiated by AWS IP addresses"*, so the requirement is conditional. *"Turning on image tag
  immutability for repositories using a pull through cache rule will prevent Amazon ECR from updating
  images using the same tag"*. Repository creation templates exist, and can set tag immutability,
  encryption, policies and lifecycle on the repositories ECR creates on your behalf:
  <https://docs.aws.amazon.com/AmazonECR/latest/userguide/pull-through-cache.html>.

- Amazon ECR image scanning: <https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-scanning.html>.

- `aws ecr describe-images` (read 2026-10-12, Stage 8 pass 0): *"The new version of Amazon ECR Basic
  Scanning doesn't use the ImageDetail$imageScanFindingsSummary and ImageDetail$imageScanStatus
  attributes from the API response to return scan results. Use the DescribeImageScanFindings API
  instead."* Measured the same day, the response carried neither attribute for 14 scanned images:
  <https://docs.aws.amazon.com/cli/latest/reference/ecr/describe-images.html>. Its waiter polls every
  5 s and exits 255 after 60 checks, shorter than the 442 s one `dev-env` scan took:
  <https://docs.aws.amazon.com/cli/latest/reference/ecr/wait/image-scan-complete.html>.

- Amazon ECR basic scanning, its troubleshooting, the `ImageScanStatus` and `DescribeImageScanFindings`
  references and the service quotas (read 2026-11-22, R1, for `SUP-437`): none names a maximum number of
  vulnerabilities, a scan failing on one, or *"exceeds the maximum supported with Basic Scanning"*; basic
  scanning *"uses AWS native technology"*; the quotas are 100,000 basic scans per registry per 24 hours and
  one scan per image per 24 hours; `ImageScanStatus` lists `FAILED` and `LIMIT_EXCEEDED` without describing
  either: <https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-scanning-basic.html>,
  <https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-scanning-troubleshooting.html>,
  <https://docs.aws.amazon.com/AmazonECR/latest/APIReference/API_ImageScanStatus.html>,
  <https://docs.aws.amazon.com/AmazonECR/latest/APIReference/API_DescribeImageScanFindings.html>,
  <https://docs.aws.amazon.com/AmazonECR/latest/userguide/service-quotas.html>.

- The GitHub Actions the offline gates use (Stage 8 step 6.2, read 2026-10-12: each release's date and
  commit from the GitHub API, each `action.yml`'s inputs at that commit):
  <https://github.com/actions/checkout> (v7.0.1), <https://github.com/actions/cache> (v6.1.0),
  <https://github.com/astral-sh/setup-uv> (v10.2.0), <https://github.com/hashicorp/setup-terraform>
  (v4.0.1), <https://github.com/terraform-linters/setup-tflint> (v6.3.1).

- IAM role principals in a trust policy (read 2026-10-12, for Stage 8 step 4.3): *"If your `Principal`
  element in a role trust policy contains an ARN that points to a specific IAM role, then that ARN
  transforms to the role's unique principal ID when you save the policy"*, and a role deleted and
  re-created *"has a new principal ID that does not match the ID stored in the trust policy"*. The deploy
  runner's role is `[P]` on this reading:
  <https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_principal.html>.

- EventBridge and read-only management events (read 2026-10-12, for Stage 8 step 4.6): a rule in state
  `ENABLED` matches every event *"except for read-only AWS management events delivered through
  CloudTrail"*; `ENABLED_WITH_ALL_CLOUDTRAIL_MANAGEMENT_EVENTS` matches those too, and the page's own
  example is a rule for STS `AssumeRole`:
  <https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-service-event-cloudtrail-management.html>.
  The list of read-only events not named `Describe`, `Get` or `List` carries STS `AssumeRole`,
  `AssumeRoleWithSAML` and `AssumeRoleWithWebIdentity`:
  <https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-service-management-event-list.html>. The
  AWS provider's `aws_cloudwatch_event_rule` takes the state in its `state` argument:
  <https://github.com/hashicorp/terraform-provider-aws/blob/main/website/docs/r/cloudwatch_event_rule.html.markdown>.
  Its price page (read 2026-10-12): *"AWS management events are ingested by the event bus for free"*, so
  the misuse rules cost nothing to receive what they match: <https://aws.amazon.com/eventbridge/pricing/>.
- CloudTrail's record of a cross-account `AssumeRole` in the role's own account (read 2026-10-13, for Stage 8
  step 4.6): *"CloudTrail logs AssumeRole calls in the role-owning account (the account being accessed)"*,
  with `userIdentity` of type `AWSAccount`, the caller's `principalId` and `accountId`, and no `arn`; the
  post is dated 2016-11-16:
  <https://aws.amazon.com/blogs/security/aws-cloudtrail-now-tracks-cross-account-activity-to-its-origin/>.
  EventBridge's comparison operators (read 2026-10-13): `anything-but` *"matches anything except what's
  specified in the rule"*, and only `exists` speaks of an absent field:
  <https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-create-pattern-operators.html>.
  EventBridge's input transformation (read 2026-10-13, for the misuse alert's message): a variable whose
  path the event lacks is dropped from the output, extracted values are not escaped, and a multi-line
  string template is one quoted string per line:
  <https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-transform-target-input.html>.
- The pins and behaviours Stage 8 pass 2 read (2026-10-13, for steps 2.2 and 5.1-5.4):
  - GitLab v19.4.2's Secret Detection template: `secret_detection` extends `.secret-analyzer`, which sets
    `allow_failure: true`, and runs in a branch pipeline when `CI_COMMIT_BRANCH` is set; its analyzer is
    `secrets:$SECRETS_ANALYZER_VERSION`, `"7"` by default:
    <https://gitlab.com/gitlab-org/gitlab/-/raw/v19.4.2-ee/lib/gitlab/ci/templates/Jobs/Secret-Detection.gitlab-ci.yml>.
    The analyzer's registry: `7` and `7.40.0` are one image created 2026-10-10, `7.39.0` was created
    2026-09-10: <https://registry.gitlab.com/v2/security-products/secrets/tags/list>.
  - `pip-audit` 2.10.1, uploaded 2026-06-10: <https://pypi.org/pypi/pip-audit/json>. Its README at that
    tag: `--disable-pip` *"can only be used with hashed requirements files or if the `--no-deps` flag has
    been provided"*, the vulnerability service defaults to `pypi` (`osv` the alternative), exit code 1
    means a vulnerability was found, and each JSON `vulns` entry carries `fix_versions`:
    <https://raw.githubusercontent.com/pypa/pip-audit/v2.10.1/README.md>.
  - The SageMaker Distribution's v4.5 template appends `ALL ALL=(ALL) NOPASSWD: ALL` to `/etc/sudoers`,
    the passwordless sudo a job's `sudo -n chown` relies on (decision 8):
    <https://raw.githubusercontent.com/aws/sagemaker-distribution/main/template/v4/v4.5/Dockerfile>.
  - uv's images: `0.12.17-python3.12-bookworm-slim` answers `MANIFEST_UNKNOWN`, and the `0.12.17` Python
    3.12 tags are alpine, trixie and dhi, so the gates run `0.12.17-python3.12-trixie-slim`:
    <https://ghcr.io/v2/astral-sh/uv/tags/list>.
  - The AWS CLI image the scan gate runs, `2.37.12`, by its digest:
    <https://public.ecr.aws/v2/aws-cli/aws-cli/manifests/2.37.12>.
  - BuildKit's rootless tags: `rootless` and `v0.34.0-rootless` are one digest, pushed 2026-10-07:
    <https://hub.docker.com/v2/repositories/moby/buildkit/tags?page_size=50&name=rootless&ordering=last_updated>.
  - PyPI's upload dates for `app-etl`'s newest dependencies: pyarrow 26.0.0 and ruff 0.17.0 on 2026-10-09,
    iniconfig 2.3.1 on 2026-10-06, which `exclude-newer = "2026-09-29T00:00:00Z"` keeps out of the lock
    (it holds 25.0.1, 0.16.9 and 2.3.0): <https://pypi.org/pypi/pyarrow/26.0.0/json>, the same path for
    each package.
  - The upper bounds behind the dev-env accepted list (read 2026-10-25, the `gates-v0.5.0` entries):
    autogluon.multimodal 1.6.1 requires `Pillow<13,>=10.0.1`, `fsspec[http]<=2025.3` and `nltk<3.11,>=3.10`,
    autogluon.core 1.6.1 `setuptools<82`: <https://pypi.org/pypi/autogluon.multimodal/1.6.1/json>,
    <https://pypi.org/pypi/autogluon.core/1.6.1/json>; the fixed versions' upload dates, pillow 13.0.0 on
    2026-10-16 and setuptools 84.1.0 on 2026-10-19: <https://pypi.org/pypi/pillow/13.0.0/json>,
    <https://pypi.org/pypi/setuptools/84.1.0/json>.
- GitLab's job timeout (read 2026-12-04, for `promotion.md` N.11.4 and `app-ml`'s `staging-test`): a
  runner's maximum job timeout applies when it is shorter than the job's, and the job's applies otherwise,
  so a job's `timeout: 90m` on the deploy runner, whose maximum is 3,600 s, ends at 60 minutes:
  <https://docs.gitlab.com/ci/runners/configure_runners/#set-the-maximum-job-timeout>. The YAML reference's
  `timeout` keyword was not received verbatim: <https://docs.gitlab.com/ci/yaml/#timeout>.
- The GitLab CI rules `scripts/check-gitlab-ci.py` encodes (read 2026-10-14, after pipeline #12 of
  `awsds/app-etl`; Stage 8 step 6.4):
  - The YAML reference: the global keywords are `default`, `include`, `stages`, `variables` and
    `workflow`, with `image`, `services`, `cache`, `before_script` and `after_script` deprecated at the
    top level; the job keywords; an `include:local` path is relative to the project root; a missing need
    without `optional` fails the pipeline; `pages` as a job name is deprecated:
    <https://docs.gitlab.com/ci/yaml/>.
  - Includes: nested includes merge first, a later include wins over an earlier one and the including
    file over both; `configs/*.yml` matches one folder and `configs/**.yml` its subfolders too; a file
    included twice takes effect where it was last included: <https://docs.gitlab.com/ci/yaml/includes/>.
  - `Entry::Root` at v19.4.2: `ALLOWED_KEYS` holds the ten global keywords and eight carry `reserved:
    true`; `filter_jobs!` takes any other top-level key as a job, and `default` or `workflow` too when
    its mapping matches a job type, which `Entry::Job` decides by `script` or `run` and `Entry::Bridge` by
    `trigger` or `needs`:
    <https://gitlab.com/gitlab-org/gitlab/-/raw/v19.4.2-ee/lib/gitlab/ci/config/entry/root.rb>,
    <https://gitlab.com/gitlab-org/gitlab/-/raw/v19.4.2-ee/lib/gitlab/ci/config/entry/job.rb>,
    <https://gitlab.com/gitlab-org/gitlab/-/raw/v19.4.2-ee/lib/gitlab/ci/config/entry/bridge.rb>.
  - The YAML processor at v19.4.2: an undefined need or dependency raises `<job> job: undefined need:
    <name>`, an `optional` need returns before that check, each `rules:` entry's `needs` is validated
    the same way, and a duplicated need and a need in a later stage are refused separately:
    <https://gitlab.com/gitlab-org/gitlab/-/raw/v19.4.2-ee/lib/gitlab/ci/yaml_processor.rb>.

- Amazon ECR private image replication (cross-account — the fallback if SageMaker custom images cannot be pulled cross-account from Production): <https://docs.aws.amazon.com/AmazonECR/latest/userguide/replication.html>.

- Amazon Inspector, supported operating systems and programming languages (read 2026-08-22, for the
  paid upgrade Stage 7 decision 2 defers). For ECR container images the supported languages are C#,
  Go (and the Go toolchain), Java (and the JDK), JavaScript, PHP, Python, Ruby and Rust — *"Amazon
  Inspector doesn't scan for toolchain vulnerabilities in Rust"* is the one carve-out named. Julia and
  R appear nowhere on the list, which makes the Julia/R half of the `dev-env` image an accepted
  residual (`institutional-delta.md`, the image-scanning row):
  <https://docs.aws.amazon.com/inspector/latest/user/supported.html>. The companion page: *"With basic
  scanning, you can configure your repositories to scan on push… With enhanced scanning, you scan for
  operating system and programming language package vulnerabilities"*; basic is billed through ECR,
  enhanced through Inspector: <https://docs.aws.amazon.com/inspector/latest/user/scanning-ecr.html>.

- ECR lifecycle policy properties (read 2026-08-22, for the image tag convention in
  [`SMUS.md`](SMUS.md) §Custom images). `tagPrefixList` matches a prefix only (*"if your images are
  tagged as `prod`, `prod1`, `prod2` … you would use the tag prefix `prod`"*); `tagPatternList` takes
  patterns with up to four `*` wildcards each, so it can match a suffix, and the page calls it *"best
  practice"*. The two are mutually exclusive in one rule — each is required only when the other is
  absent and `tagStatus` is `tagged` — and for both, *"if you specify multiple tags, only the images
  with all specified tags are selected"*: an AND, where a list reads like an OR:
  <https://docs.aws.amazon.com/AmazonECR/latest/userguide/lifecycle_policy_parameters.html>.

- GitLab SAML SSO for self-managed instances (login works in CE; SAML group sync is a paid-tier feature): <https://docs.gitlab.com/ee/integration/saml.html>.

- GitLab Linux package (Omnibus), SSL configuration (read 2026-09-05; Stage 7 step 1.3). *"Let's
  Encrypt is enabled by default if `external_url` is set with the HTTPS protocol and no other
  certificates are configured"*, and *"GitLab attempts to renew any Let's Encrypt certificate with
  every reconfigure"* — so on a `.internal` name behind a proxy, `letsencrypt['enable'] = false` is
  mandatory, or every reconfigure fails against an unreachable ACME server. The certificate pair is
  hostname-named (`/etc/gitlab/ssl/<host>.crt` at 644, `.key` at 600), and a custom CA root is
  trusted by dropping `.crt` files into `/etc/gitlab/trusted-certs/` followed by `gitlab-ctl
  reconfigure` — INT-19's fourth client surface: <https://docs.gitlab.com/omnibus/settings/ssl/>.

- GitLab Linux package, environment variables (read 2026-09-05). The proxy is configured per
  component: `gitlab_rails['env']`, `gitaly['env']`, `gitlab_workhorse['env']`, `gitlab_pages['env']`
  and `registry['env']`, each taking `http_proxy`/`https_proxy`. `no_proxy` takes wildcard syntax for
  an internal domain and must not carry a port — a port there breaks DNS resolution during repository
  mirroring: <https://docs.gitlab.com/omnibus/settings/environment-variables/>.

- GitLab Runner behind an HTTP proxy (read 2026-09-05; why Stage 7 step 6.2 has four sub-items). The
  runner service needs its own systemd drop-in
  (`/etc/systemd/system/gitlab-runner.service.d/http-proxy.conf`), the docker daemon needs a second
  one, and build containers are handed the values through `config.toml`'s `environment` — in both
  cases, because *"certain programs expect `HTTP_PROXY` and others `http_proxy`"*. `NO_PROXY`
  wildcards work only as suffixes — not as prefixes, and not as CIDR notation — so an RFC1918 block
  written there is silently ignored (6c step 5.6): <https://docs.gitlab.com/runner/configuration/proxy/>.

- Docker's client proxy configuration (read 2026-12-03, for Stage 8 step 1.2): a new container's proxy
  variables are set to reflect the `proxies` block of `~/.docker/config.json`, `noProxy` setting
  `NO_PROXY` and `no_proxy`, with no exception for an image's own `ENV`, and an existing container is not
  changed: <https://docs.docker.com/engine/cli/proxy/>.

- GitLab Pages administration (read 2026-09-05; two Stage 7 questions). For a wildcard Pages domain
  served through the Omnibus nginx proxy no secondary IP address is required (a second address is
  needed only for custom domains); the Pages domain must not be a subdomain of `external_url` (D36's
  two-apex rule); and access control is available in the Free tier
  (`gitlab_pages['access_control'] = true`): <https://docs.gitlab.com/administration/pages/>.

- S3 Lifecycle, expiring objects (read 2026-10-18; Stage 7 step 8.2, the GitLab backups). In a
  versioning-enabled bucket an `Expiration` action acts on current versions only and adds a delete
  marker, which makes the current version noncurrent; `NoncurrentVersionExpiration` then deletes the
  noncurrent versions for good; S3 may remove an object some time after its expiration date; and
  `HeadObject` and `GetObject` return the date a current version expires (the `Expiration` header),
  which is how the two backups were dated:
  <https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-expire-general-considerations.html>.

- GitLab releases and the generic package registry (read 2026-10-15, Stage 8 decision 20). A release
  holds links, not files; the release fields page points a release's binaries at the generic package
  registry and advises against linking job artifacts, *"because artifacts are ephemeral and are used
  to pass data in the same pipeline"*:
  <https://docs.gitlab.com/user/project/releases/release_fields/>. Generic packages are in the Free
  tier and on Self-Managed; a job publishes and downloads with its `CI_JOB_TOKEN`; GitLab stores each
  file's SHA256 (`file_sha256` in the package files API, `X-Checksum-SHA256` on a download object
  storage does not redirect); and a package published again under an existing name and version gains
  the new files unless the group's "Allow duplicates" for Generic, on by default and changed by an
  Owner, is turned off: <https://docs.gitlab.com/user/packages/generic_packages/>. Protection rules
  cover generic packages since GitLab 18.2, and with none *"By default, any user with the Developer,
  Maintainer, or Owner role can create, edit, and delete packages"*; the delete protection arrived in
  17.10 behind the feature flag `packages_protected_packages_delete`, off by default:
  <https://docs.gitlab.com/user/packages/package_registry/package_protection_rules/>.
  `glab release create --use-package-registry` uploads the files to the project's generic package
  registry and links them to the release, and in a job `CI_JOB_TOKEN` signs it in when
  `GLAB_ENABLE_CI_AUTOLOGIN=true`: <https://docs.gitlab.com/cli/release/create/>.

- GitLab's `cli` image, the one the `release` keyword runs `glab` from, pinned by digest in
  `examples/app-etl/.gitlab-ci.yml` (read 2026-10-16, Stage 8 step 2.5). The registry's token:
  <https://gitlab.com/jwt/auth?service=container_registry&scope=repository:gitlab-org/cli:pull>; the
  tags: <https://registry.gitlab.com/v2/gitlab-org/cli/tags/list>; a tag's manifest, whose digest the
  job pins: <https://registry.gitlab.com/v2/gitlab-org/cli/manifests/v1.120.0>; the releases and
  their dates (v1.120.0 on 2026-09-29, v1.119.0 on 2026-09-22, v1.123.0 on 2026-10-13):
  <https://gitlab.com/api/v4/projects/gitlab-org%2Fcli/releases>.

- Amazon S3 conditional writes enforced by a bucket policy (read 2026-10-15, Stage 8 decision 20's
  optional deny). The condition keys `s3:if-none-match` and `s3:if-match` enforce conditional writes
  in a general purpose bucket; the enforcement covers `PutObject` and `CompleteMultipartUpload`, the
  multipart calls that take no conditional header are exempted through `s3:ObjectCreationOperation`,
  and a `CopyObject` into the bucket then fails, *"with a `403 Access Denied` error"* without the
  header and *"with a `501 Not Implemented` response"* with it:
  <https://docs.aws.amazon.com/AmazonS3/latest/userguide/conditional-writes-enforce.html>.

- AWS CodeArtifact external connections (read 2026-09-05; what makes design B work for packages): the
  service fetches from the public repository, so a client with no internet still resolves a package
  that has never been cached. Each repository can have only one external connection, which is why
  `pypi` (`public:pypi`) and `crates` (`public:crates-io`) are two repositories rather than one; the
  supported set is enumerated on the page:
  <https://docs.aws.amazon.com/codeartifact/latest/ug/external-connection.html>.

- AWS CodeArtifact, the S3 gateway endpoint a client in a VPC needs (read 2026-10-11, Stage 7 step 5.3):
  package assets download from an AWS-owned `assets-<AWS account>-<region>` bucket through the S3 gateway
  endpoint, so its policy has to admit that bucket, and *"an Amazon S3 endpoint is not needed when using
  Python or Swift package formats"* — `crates` needs it, `pypi` does not. `describe-domain` returns the
  domain's `s3BucketArn`:
  <https://docs.aws.amazon.com/codeartifact/latest/ug/create-s3-gateway-endpoint.html>.

- AWS CodeArtifact generic packages (read 2026-10-15, Stage 8 decision 20): `publish-package-version`
  uploads one asset per call with its SHA256 (`--asset-sha256`), *"used as an integrity check to
  verify that the file contents have not changed after they were originally sent"*, and a version
  published without `--unfinished` is `Published` and takes no further asset:
  <https://docs.aws.amazon.com/codeartifact/latest/ug/publishing-using-generic-packages.html>.

- AWS CodeArtifact (package proxy for egress design B; check the supported formats page for Cargo, and note that Julia and CRAN are not covered): <https://docs.aws.amazon.com/codeartifact/latest/ug/welcome.html>.

- Julia `PkgServer.jl` (self-hosted Julia package server, the D5(B) fallback for Julia): <https://github.com/JuliaPackaging/PkgServer.jl>.

- Posit Package Manager (commercial CRAN mirror, the D5(B) fallback for R): <https://posit.co/products/enterprise/package-manager/>.

- `panamax` (crates.io mirror, an alternative D5(B) fallback for Rust): <https://github.com/panamax-rs/panamax>.

- GitLab installation options: <https://about.gitlab.com/install/>.

- GitLab Pages: <https://docs.gitlab.com/ee/user/project/pages/>.

- GitLab back up and restore: <https://docs.gitlab.com/ee/administration/backup_restore/>.

- GitLab CI/CD OIDC federation with AWS: <https://docs.gitlab.com/ee/ci/cloud_services/aws/>.

- Stage 7's documentation pass (read 2026-08-16):
  - *Protected environments and deployment approvals are Premium* — the tier line behind Lesson 12 and the
    two Stage 8 gates (Stage 7 step 3.3): <https://docs.gitlab.com/ci/environments/protected_environments/>.
  - *SAML Group Sync is Premium* (login itself is Free; memberships stay hand-maintained):
    <https://docs.gitlab.com/user/group/saml_sso/group_sync/>.
  - *Runner authentication tokens* — runners are created first (UI/API), then registered with a `glrt-…`
    token; registration tokens are deprecated with removal scheduled for 20.0 (Stage 7 step 6.1):
    <https://docs.gitlab.com/runner/register/>.
  - *GitLab backups* — `gitlab-backup create` uploads to S3 via `backup_upload_connection`;
    `gitlab-secrets.json` and `gitlab.rb` are excluded, and a restore without the secrets file cannot
    decrypt the database — the reason for Stage 7 step 1.5's restore-or-generate flow:
    <https://docs.gitlab.com/administration/backup_restore/backup_gitlab/>.
  - *Consolidated object storage* — one configuration block for artifacts/LFS/uploads, `use_iam_profile`
    (no keys — principle 2), single-bucket virtual buckets documented, backups excluded from this form
    (Stage 7 step 1.3): <https://docs.gitlab.com/administration/object_storage/>.
  - *GitLab Pages on Omnibus* — a domain distinct from the GitLab host (the cookie/XSS rationale behind
    `pages.internal`), the wildcard record + wildcard certificate shape, `pages_external_url` +
    `pages_nginx` TLS keys, and access control as a Free-tier feature (Stage 7 step 4):
    <https://docs.gitlab.com/administration/pages/>.
  - *NGINX settings in Omnibus, GitLab 19.2 and later* — the GitLab vhost's settings under
    `gitlab_rails['nginx']`, each service's vhost under its own key (`gitlab_pages['nginx']`,
    `registry['nginx']`, `gitlab_kas['nginx']`), the daemon's settings still under `nginx[...]`, legacy
    `nginx[...]` vhost keys carried forward with a deprecation warning, and an `nginx[...]` setting never
    copied to a service's vhost; the SSL page's manual certificate takes
    `gitlab_rails['nginx']['ssl_certificate']` the same way (the template's keys since 2026-11-10):
    <https://docs.gitlab.com/omnibus/settings/nginx/>.
  - *Omnibus's NGINX translation code* — `translate_service_nginx_settings` prints `pages_nginx has been
    deprecated` and copies every `pages_nginx` key, `enable` included, to `gitlab_pages['nginx']` where
    the new key is unset; `translate_client_settings` does the same from `nginx[...]` to
    `gitlab_rails['nginx']`. Read at `master` (19.5.3) on 2026-11-10, while the Pages page above still
    documents `pages_nginx`:
    <https://gitlab.com/gitlab-org/omnibus-gitlab/-/raw/master/files/gitlab-cookbooks/nginx/libraries/nginx.rb>,
    <https://gitlab.com/gitlab-org/omnibus-gitlab/-/raw/master/files/gitlab-cookbooks/gitlab/libraries/gitlab_rails.rb>.
  - *Omnibus supported OSes* — Amazon Linux 2023 is supported since 16.3.0, amd64 and arm64, which is
    what lets the GitLab host keep the project's AL2023/SSM-parameter AMI pattern (Stage 7 step 1.2):
    <https://docs.gitlab.com/administration/package_information/supported_os/>.
  - *Kaniko is archived* (2025-06) and its GitLab tutorial removed — container builds use BuildKit rootless
    or Buildah (Stage 7 step 6.2): <https://github.com/GoogleContainerTools/kaniko> and the removed page
    <https://docs.gitlab.com/ci/docker/using_kaniko/>.
  - *ECR pull-through cache* — the supported upstreams, the `ecr-pullthroughcache/…` secret-name
    requirement for credentialed ones, the immutability trap (an immutable tag blocks the cache
    update) and the first-pull internet-route requirement (Stage 7 step 5.2):
    <https://docs.aws.amazon.com/AmazonECR/latest/userguide/pull-through-cache.html>.
  - *GitLab Linux package troubleshooting - the systemd ordering conflict with cloud-init* (read
    2026-10-12, after the first boot deadlocked at `systemctl start gitlab-runsvdir`): *"The GitLab
    systemd unit file by default uses `multi-user.target` for both `After` and `WantedBy` fields"*, which
    *"interacts poorly with cloud-init's own unit ordering"*; the fix is `package['systemd_after']` and
    `package['systemd_wanted_by']` in `gitlab.rb`, then `gitlab-ctl reconfigure` and `systemctl restart
    gitlab-runsvdir`. The page gives no example values; `tooling/` uses `network-online.target`
    (Stage 7 step 1.3): <https://docs.gitlab.com/omnibus/troubleshooting/>.
  - *GitLab health check endpoints and the monitoring IP allowlist* (read 2026-10-12, after the
    bootstrap's readiness probe read `404` on a host that was up): *"To access monitoring resources, the
    requesting client IP needs to be included in the allowlist"*, and *"with default allowlist settings,
    the probes can be accessed from localhost"*; the Linux package setting is
    `gitlab_rails['monitoring_whitelist'] = ['127.0.0.0/8', '192.168.0.1']`. A probe that connects by
    name arrives from the host's VPC address, so `tooling/`'s bootstrap resolves the name to loopback
    (Stage 7 step 1.5): <https://docs.gitlab.com/administration/monitoring/health_check/> and
    <https://docs.gitlab.com/administration/monitoring/ip_allowlist/>.
  - *ECR repository creation templates* (read 2026-10-12, Stage 7 step 5.2): a template matches new
    repositories by prefix and sets tag mutability, encryption, lifecycle and repository policies at
    creation only; the cache's templates say `MUTABLE`, since immutability *"will prevent Amazon ECR from
    updating images using the same tag"*. Re-read the same day after the first pull failed: the creation
    role *"must be provided when using repository tags and/or KMS in the template, otherwise the
    repository creation will fail"*; without one, ECR creates as `AWSServiceRoleForECRTemplate`, whose
    `ECRTemplateServiceRolePolicy` grants `ecr:CreateRepository` alone (read with `aws iam
    get-policy-version`):
    <https://docs.aws.amazon.com/AmazonECR/latest/userguide/repository-creation-templates.html>.
  - *ECR pull-through cache, the multi-architecture rule* (read 2026-10-12, after `pause:3.10` stored two
    Windows images of 270 and 308 MB): *"the manifest list and each image referenced in the manifest list
    are pulled to the Amazon ECR repository. If you only want to pull a specific architecture, you can
    pull the image using the image digest or tag associated with the architecture"*:
    <https://docs.aws.amazon.com/AmazonECR/latest/userguide/pull-through-cache.html>.
  - *Amazon ECR Docker Credential Helper* (read 2026-10-12, Stage 7 step 6.1): v0.12.0 (2026-02-27), the
    `linux-amd64` binary and its `.sha256` in the release bucket the release page links, built with
    `CGO_ENABLED=0` (`scripts/build_binary.sh`), so it runs in Alpine and glibc images alike. `runners/`
    pins version and digest and mounts it into every job, where `credHelpers` in `~/.docker/config.json`
    turns the instance role into the registry login:
    <https://github.com/awslabs/amazon-ecr-credential-helper/releases/tag/v0.12.0>.
  - *BuildKit's Dockerfile, the `rootless` stage* (read 2026-10-12): it ends in `USER 1000:1000`, so
    `apk add` fails inside `moby/buildkit:rootless` and a job cannot install a registry client there:
    <https://github.com/moby/buildkit/blob/master/Dockerfile>.
  - *The GitLab package repositories for Amazon Linux 2023* (read 2026-10-12, Stage 7 steps 1.5 and 6.2):
    the `.repo` files the install scripts download, `baseurl=https://packages.gitlab.com/gitlab/gitlab-ce/amazon/2023/$basearch`
    and `.../runner/gitlab-runner/amazon/2023/$basearch`, with their three GPG keys each. Both hosts write
    the file themselves and add a per-repository `proxy=` line, because `dnf.conf`'s global proxy would send
    the AL2023 repositories, which come through the S3 gateway, at the proxy (6c 5.8):
    <https://packages.gitlab.com/install/repositories/gitlab/gitlab-ce/amazon/2023/config_file.repo> and
    <https://packages.gitlab.com/install/repositories/runner/gitlab-runner/amazon/2023/config_file.repo>.
  - *GitLab Runner versions, and one release installed by name* (read 2026-10-16, Stage 8 decision 24): a
    runner's major.minor should stay in sync with the server's; minor updates are backward compatible,
    and a version difference can leave features unavailable:
    <https://docs.gitlab.com/runner/#gitlab-runner-versions>. A release is installed by its name, the
    RHEL example being `gitlab-runner-17.2.0-1`: <https://docs.gitlab.com/runner/install/linux-repository/>.
    The `amazon/2023` index lists every release, each `gitlab-runner` requiring
    `gitlab-runner-helper-images` of its own version and release (19.4.1 on 2026-09-24, 19.5.0 on
    2026-10-15): <https://packages.gitlab.com/runner/gitlab-runner/amazon/2023/x86_64/repodata/repomd.xml>.
  - *GitLab CE, one release installed by name* (read 2026-10-16, Stage 7 decision 10): the upgrade page
    gives `gitlab-ce-<version>-ce.0.amazon2023` for a release on Amazon Linux 2023:
    <https://docs.gitlab.com/update/package/>. The restore page restores a backup only into the version
    and edition that created it and names the `GitLab version mismatch` error:
    <https://docs.gitlab.com/administration/backup_restore/restore_gitlab/>. The zero-downtime page says
    `/etc/gitlab/skip-auto-reconfigure` keeps an upgrade from running `gitlab-ctl reconfigure`:
    <https://docs.gitlab.com/update/zero_downtime/>. The `amazon/2023` `aarch64` index lists every CE
    release (19.4.2 built 2026-10-07, 19.5.0 on 2026-10-15):
    <https://packages.gitlab.com/gitlab/gitlab-ce/amazon/2023/aarch64/repodata/repomd.xml>. gitlab.com's
    API names a tag's commit, against which the help page's `gon.revision` is read (`ecff27ae760` is
    `v19.4.2`):
    <https://gitlab.com/api/v4/projects/gitlab-org%2Fgitlab-foss/repository/tags/v19.4.2>.
  - *Terraform's `ignore_changes`* (read 2026-10-16, Stage 8 decision 25): the listed attributes are
    considered when a create is planned and ignored when an update is; the page says nothing of a
    replacement, which a `terraform_data` stand-in measured the same day (the configuration's value):
    <https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle>.
  - *The AMI public parameters* (read 2026-10-16, Stage 8 decision 25): the EC2 page that recommends
    `/aws/service/ami-amazon-linux-latest/…` and Parameter Store's page on public parameters, neither
    saying that the history and the version selectors are refused (`lessons.md`, Systems Manager):
    <https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/finding-an-ami-parameter-store.html> and
    <https://docs.aws.amazon.com/systems-manager/latest/userguide/parameter-store-public-parameters.html>.
  - *GitLab Runner with a self-signed or private CA* (read 2026-10-12, Stage 7 step 6.1): the runner reads
    `/etc/gitlab-runner/certs/<gitlab host>.crt` on its own, passes it to the helper as
    `CI_SERVER_TLS_CA_FILE` for the clone and the artifacts, and a job's own scripts see it only through a
    volume mapped to `/etc/gitlab-runner/certs/ca.crt`:
    <https://docs.gitlab.com/runner/configuration/tls-self-signed/>.
  - *GitLab Runner advanced configuration* (read 2026-10-12): `[[runners]] environment` as `KEY=VALUE`
    strings, `tls-ca-file`, and `[runners.docker]` `security_opt`, `volumes`, `pull_policy`, `privileged`:
    <https://docs.gitlab.com/runner/configuration/advanced-configuration/>.
  - *Building images with BuildKit in GitLab CI* (read 2026-10-12, Stage 7 step 6.3): the rootless image
    `moby/buildkit:rootless` with `entrypoint: [""]`, `BUILDKITD_FLAGS: --oci-worker-no-process-sandbox`,
    `buildctl-daemonless.sh build ... --output type=image,name=...,push=true`, a hand-written
    `~/.docker/config.json` for the registry, and the warning that a non-privileged docker executor needs
    the syscalls BuildKit uses (`security_opt`, or rootless Buildah) — the page names no `seccomp=unconfined`
    and warns against it: <https://docs.gitlab.com/ci/docker/using_buildkit/>.
  - *AWS Price List Query API* (`aws pricing get-products`, read 2026-10-12 for the EBS snapshot rate): the
    filtered read of the same catalogue the bulk offer files publish, served from `us-east-1`:
    <https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/using-price-list-query-api.html>.
  - *ECR scanning types* — basic (free, OS-only, scan-on-push, findings via
    `DescribeImageScanFindings`) versus enhanced (Amazon Inspector, OS + language packages, continuous,
    metered) — Stage 7 decision 2: <https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-scanning.html>.
  - *CodeArtifact Cargo support* (GA 2024-06, external connection `public:crates-io` — closes the
    confirm-half of `docs/plan/open-questions.md` item 5's Rust row at the documentation level; the
    in-practice half stays at Stage 6): <https://docs.aws.amazon.com/codeartifact/latest/ug/configure-use-cargo.html>.
  - *Custom SAML 2.0 applications in IAM Identity Center* — the ACS URL / SAML audience fields and
    attribute mappings Stage 7 step 3.1 names: <https://docs.aws.amazon.com/singlesignon/latest/userguide/samlapps.html>.
  - *GitLab Pages, the `pages` job keyword* (read 2026-10-12, Stage 7 step 4.2): a job with `pages: true`
    *"publishes the default public directory"*, and *"every new project uses Pages unique domains"*, which is
    why `app-etl`'s site is `app-etl-ffa1fa.awsds-pages.internal` and `$CI_PAGES_URL` is the way a job finds it:
    <https://docs.gitlab.com/user/project/pages/>.
  - *CodeConnections hosts for self-managed GitLab* — a host needs network reach to the instance, which the
    no-VPC domain account does not have (INT-13's expected failure, Stage 7 step 7.2):
    <https://docs.aws.amazon.com/dtconsole/latest/userguide/connections-host.html>.
  - *Prices measured for this pass* (Lesson 6, the bulk API): Secrets Manager
    <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSSecretsManager/current/us-west-2/index.json>
    and Amazon Inspector v2
    <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonInspectorV2/current/us-west-2/index.json>.

- The load history of GitLab and the runners, read 2026-10-24 against their instance types (Stage 7's and
  Stage 8's logs):
  - *GitLab installation requirements*: a single node's baseline is 8 vCPU and 16 GB; a memory-constrained
    one runs with at least 8 GB; burstable types are discouraged for inconsistent performance; swap is
    disabled where possible: <https://docs.gitlab.com/install/requirements/>.
  - *Running GitLab in a memory-constrained environment*: 2 GB of RAM and 1 GB of swap at the least, and
    what each setting saves (Puma's single mode 100-400 MB, the monitoring stack about 300 MB):
    <https://docs.gitlab.com/omnibus/settings/memory_constrained_envs/>.
  - *Burstable performance instances, key concepts*: T3, T3a, T4g and T8i launch `unlimited` with no launch
    credits, accrue at most a day's earnings (864 credits for a `t4g.large`), and keep the balance for seven
    days after a stop:
    <https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/burstable-credits-baseline-concepts.html>.
  - *Amazon EC2 M8i and M8i-flex*: Xeon 6 at a sustained 3.9 GHz all-core turbo; M8i-flex from large to
    16xlarge, at full compute performance 95% of the time: <https://aws.amazon.com/ec2/instance-types/m8i/>.

- Amazon MWAA (Managed Workflows for Apache Airflow): <https://docs.aws.amazon.com/mwaa/latest/userguide/what-is-mwaa.html>.

- Amazon MWAA pricing (environment fee billed hourly, at one-second resolution, for as long as the environment exists): <https://aws.amazon.com/managed-workflows-for-apache-airflow/pricing/>.

- AWS Price List bulk API, used to read the authoritative `us-west-2` MWAA rates: <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonMWAA/current/us-west-2/index.json>.
- AWS Price List bulk API, Amazon Q — read 2026-09-12 for Q Developer Pro's per-user rate in three
  Regions (`docs/PRICING.md`, *Amazon Q Developer*): <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonQ/current/us-east-1/index.json>,
  <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonQ/current/us-west-2/index.json> and
  <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonQ/current/eu-central-1/index.json>.

- Amazon MWAA environment classes (`mw1.micro` ... `mw1.2xlarge`): <https://docs.aws.amazon.com/mwaa/latest/userguide/environment-class.html>.

- Amazon MWAA `mw1.micro` environments announcement: <https://aws.amazon.com/blogs/big-data/introducing-amazon-mwaa-micro-environments-for-apache-airflow/>.

- Amazon MWAA Serverless (pay per task, GA November 2025 - relevant to D7): <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/what-is-mwaa-serverless.html>.

- MWAA Serverless networking — the page that decided D38's contingency had no candidate (read
  2026-09-05). It describes two VPC shapes, and the requirements lists read as contradictory until
  the section headings are read with them (Lesson 41). *Public routing over the internet*: the
  subnets *"must have a route table to a NAT device (gateway or instance)"* and two NAT gateways are
  listed as required infrastructure. *Private routing without internet access*: the subnets *"must
  not have a route table to a NAT device (gateway or instance), nor an internet gateway"*, and are
  served by VPC endpoints with private DNS enabled, associated to both private subnets and to the
  workflow's security group. Common to both: minimum 2, maximum 16 subnets, *"these subnets must be
  private"*, at least two in different Availability Zones, up to five security groups, and a security
  group with a self-referencing inbound rule and an outbound rule for all traffic. The companion page
  ships a CloudFormation template for the private shape whose only endpoints are `logs`, `monitoring`
  and `kms`. A claim to verify rather than to copy: the private shape's NACL is specified as inbound
  allow-all with an outbound deny-all, which a stateless ACL cannot mean literally without breaking
  the endpoints it fronts:
  <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/networking.html> and
  <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/networking-vpc.html>.

- Amazon MWAA Serverless announcement: <https://aws.amazon.com/about-aws/whats-new/2025/11/mwaa-serverless-deployment-apache-airflow-workflows/>.

- Amazon MWAA service quotas (10 environments per account per Region, 25 workers and 5 web servers per environment): <https://docs.aws.amazon.com/mwaa/latest/userguide/mwaa-quotas.html>.

- Workflows in Amazon SageMaker Unified Studio - the "Workflows" feature, which supports both MWAA Serverless and MWAA provisioned: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/workflow-orchestration.html>.

- SageMaker Unified Studio support for importing existing MWAA environments: <https://aws.amazon.com/about-aws/whats-new/2026/07/amazon-sagemaker-unified-studio-import-existing-mwaa-environments/>.

- `aws_mwaa_environment` Terraform resource (provisioned MWAA only): <https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/mwaa_environment>.

- Terraform AWS provider issue #45254, "Support for Amazon MWAA Serverless" - open, no implementation yet in the classic provider (checked 2026-08-08; re-checked 2026-08-16 - PR #45256 merged only service scaffolding, no resource: <https://github.com/hashicorp/terraform-provider-aws/pull/45256>): <https://github.com/hashicorp/terraform-provider-aws/issues/45254>.

- `AWS::MWAAServerless::Workflow` CloudFormation resource - the registry type that closes the gap above (D28): <https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-mwaaserverless-workflow.html>.

- `awscc_mwaaserverless_workflow` - the Cloud Control (awscc provider) resource generated from that registry type: <https://registry.terraform.io/providers/hashicorp/awscc/latest/docs/resources/mwaaserverless_workflow>.

- The IAM policy generator's service table, read for MWAA Serverless (`airflow-serverless`) on 2026-10-24: its condition keys are `aws:RequestTag/${TagKey}`, `aws:ResourceTag/${TagKey}` and `aws:TagKeys`, no service key, which `TagTheWorkflowsAtCreation` holds to `aws:RequestTag/Name` (Stage 10 1.5): <https://awspolicygen.s3.amazonaws.com/js/policies.js>.

- Amazon MWAA Serverless key concepts (YAML workflows, per-workflow IAM role, EventBridge Scheduler underneath, no Airflow UI): <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/mwaas-concepts.html>.

- Stage 10's documentation pass (read 2026-08-16):
  - *MWAA Serverless supported operators* — Amazon-provider operators only, no `PythonOperator`/`BashOperator`; ECS/EKS/Batch/Lambda/Glue/SageMaker are the code paths: <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/operators.html>. **Re-read 2026-10-10**: the page now lists `PythonOperator` and `BashOperator` beside the Amazon-provider operators, billed as managed tasks. The guide's document history dates the addition 2026-08-17, the day after the first reading: <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/doc-history.html>. **Re-read 2026-10-13**: `SageMakerNotebookOperator` "provides artifact execution functionality" for Unified Studio workflows, and `GlueJobOperator` "creates an AWS Glue job".
  - *The Amazon provider at 9.32.0, the version the worker pre-installs* (read 2026-10-13): `GlueJobOperator` runs `GlueJobHook.initialize_job`, which calls `get_job` on the named job before `start_job_run`, and `create_job` when the job is absent (`update_config` defaults to false); `has_job` treats only `EntityNotFoundException` as absent: <https://github.com/apache/airflow/blob/providers-amazon/9.32.0/providers/amazon/src/airflow/providers/amazon/aws/hooks/glue.py>. `SageMakerNotebookOperator` describes itself as Jupyter notebook artifact execution for Unified Studio workflows, and its hook calls the `sagemaker_studio` SDK's `execution_client.start_execution`: <https://github.com/apache/airflow/blob/providers-amazon/9.32.0/providers/amazon/src/airflow/providers/amazon/aws/operators/sagemaker_unified_studio.py> and <https://github.com/apache/airflow/blob/providers-amazon/9.32.0/providers/amazon/src/airflow/providers/amazon/aws/hooks/sagemaker_unified_studio.py>.
  - *The Amazon provider at 9.32.0, `SageMakerTrainingOperator`* (read 2026-10-20, for Stage 10 step 1.3): `execute` hands `describe_training_job` to `_get_unique_job_name` while `check_if_job_exists` is true, its default, and `_check_if_resource_exists` counts only a `ValidationException` as absent; `action_if_job_exists` takes `timestamp`, the default, or `fail`; before the create, the hook's `check_training_config` heads each `S3DataSource` channel's bucket and key through the S3 hook, whose `check_for_bucket` returns false on a 403; `print_log` tails `/aws/sagemaker/TrainingJobs`; no code in the operators or the hook stops a training or processing job: <https://github.com/apache/airflow/blob/providers-amazon/9.32.0/providers/amazon/src/airflow/providers/amazon/aws/operators/sagemaker.py>, <https://github.com/apache/airflow/blob/providers-amazon/9.32.0/providers/amazon/src/airflow/providers/amazon/aws/hooks/sagemaker.py>, <https://github.com/apache/airflow/blob/providers-amazon/9.32.0/providers/amazon/src/airflow/providers/amazon/aws/hooks/s3.py>. The API reference names `ResourceNotFound` as the error of `DescribeTrainingJob` and of `DescribeProcessingJob`: <https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_DescribeTrainingJob.html>, <https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_DescribeProcessingJob.html>. `HeadBucket` needs `s3:ListBucket`: <https://docs.aws.amazon.com/AmazonS3/latest/API/API_HeadBucket.html>.
  - *Using Python and Bash operators* (read 2026-10-10) — the code travels apart from the YAML, in the `Code` parameter (one `.py`, one `.sh` or a `.zip`; 250 MB per file and unzipped, 75 GB per account), versioned with the definition and readable back as `Code` and `CodeSnapshottedAt`; dependencies vendored at the archive root for Linux x86_64 and Python 3.12; a pre-installed set (Airflow 3.0.6, Amazon provider 9.32.0, boto3 1.43.1, dag-factory 1.0.0) that wins over any bundled version; no internet by default; a 1 vCPU / 3 GiB worker; the execution role's credentials available to the task: <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/operators-python-bash-detail.html>. **Re-read 2026-11-13**: the address answers with `custom-code-operators.html`, and the pre-installed set reads Amazon provider 9.38.0, with `apache-airflow-providers-duckdb` 0.2.1, `duckdb` 2.0.0 and `lz4` 4.4.4. **Re-read 2026-10-11**: `python_callable` takes `<module>.<function>`, and the code is extracted to `/usr/local/airflow/dags`, which is also a `BashOperator` script's working directory. Read again the same day for 6i's probe: the example's `bash_task` is an inline `bash_command` (`echo 'Hello from bash' && date`), and the operator's two accepted paths are `airflow.providers.standard.operators.bash.BashOperator` and `airflow.operators.bash.BashOperator`.
  - *`awscc_mwaaserverless_workflow`'s `code` attribute* — absent from the provider docs at `v1.98.0` (released 2026-08-19), present from `v1.99.0` (2026-08-28) (read at the release tags and the provider's changelog, 2026-10-10): <https://github.com/hashicorp/terraform-provider-awscc/blob/v1.99.0/docs/resources/mwaaserverless_workflow.md>.
  - *MWAA Serverless supported Airflow parameters* — the schedule lives in the YAML (`schedule`, cron); `retries` ≤ 3, `retry_delay` ≤ 300 s, `execution_timeout` ≤ 3 600 s; `catchup`, callbacks and `trigger_rule` are ignored: <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/supported-airflow-parameters.html>. **Re-read 2026-10-10**: `retries` defaults to 1, and the ignored lists also carry `deferrable`, `do_xcom_push` and `render_template_as_native_obj`, so a sensor holds its worker for the whole wait and a templated list arrives as a string.
  - *MWAA Serverless quotas* — 50 KB YAML, 60-minute task timeout, 100 workflows, 50 versions per workflow, 20 concurrent runs per workflow: <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/mwaa-serverless-quotas.html>.
  - *MWAA Serverless networking* — `NetworkConfiguration` optional; absent, tasks run in the service's VPC; set, ECS workers land in the customer's private subnets (≥ 2 AZs, self-referencing SG), with VPC endpoints for each service the tasks call under private routing: <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/networking.html>.
  - *MWAA Serverless execution role* — trust `airflow-serverless.amazonaws.com`, one role per workflow, `logs:CreateLogStream`/`PutLogEvents` required: <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/get-started-execution-role.html>; the service-linked role `AWSServiceRoleForAmazonMWAAServerless`, auto-created at the first `CreateWorkflow` (Lesson 17): <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/using-service-linked-roles.html>.
  - *MWAA Serverless observability* — run/task APIs, per-task log streams, the auto-created `/aws/mwaa-serverless/<id>/` group when none is named: <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/observe-with-cloudwatch.html>; EventBridge events since 2026-06 (source `aws.airflow-serverless`, 15 detail types): <https://docs.aws.amazon.com/eventbridge/latest/ref/events-ref-airflow-serverless.html> and <https://aws.amazon.com/about-aws/whats-new/2026/06/amazon-mwaa-serverless-eventbridge/>. **Re-read 2026-10-22** (Stage 10 step 3.1): every detail type carries the prefix `MWAA Serverless `, and the page's `{{MWAA Serverless Workflow Run State Change}}` is a placeholder, as the third-party update on the events says.
  - *Cloud Control API's IAM actions* (read 2026-10-22, Stage 10 step 1.5): prefixed `cloudformation:`, with no resource-level permission and no service-specific condition key: <https://docs.aws.amazon.com/cloudcontrolapi/latest/userguide/security.html>.
  - *The actions, resources and condition keys of MWAA Serverless* (service prefix `airflow-serverless`; read 2026-10-16, for Stage 8 decision 19's role): one resource type, `workflow`, `arn:${Partition}:airflow-serverless:${Region}:${Account}:workflow/${WorkflowId}`, with `aws:ResourceTag/${TagKey}`; `ListWorkflows` and `CreateWorkflow` take no resource type, and `CreateWorkflow` the keys `aws:RequestTag` and `aws:TagKeys`; the workflow-scoped actions take `aws:ResourceTag`; `CreateWorkflow` and `UpdateWorkflow` need `iam:PassRole` with `iam:PassedToService = airflow-serverless.amazonaws.com`: <https://docs.aws.amazon.com/service-authorization/latest/reference/list_mwaa-serverless.html>. A third-party listing of the same actions, read first: <https://www.awsfundamentals.com/iam/airflow-serverless>.
  - *The actions, resources and condition keys of Amazon DataZone* (read 2026-10-16, for the same role): `GetDomain` is the one action the CLI calls that takes a resource type (`domain`, `arn:${Partition}:datazone:${Region}:${Account}:domain/${DomainId}`); the project, environment and connection reads take `*`: <https://docs.aws.amazon.com/service-authorization/latest/reference/list_datazone.html>. Read again 2026-10-18 for [Stage 6f](plan/stages/stage-06f-data-governance.md) decision due 3: six condition keys, the three tag keys and `datazone:domainId`, `datazone:projectId` and `datazone:userId`, the last three on no action; `CreateAsset`, `CreateAssetRevision`, `CreateDataSource`, `UpdateDataSource`, `StartDataSourceRun`, `StartMetadataGenerationRun`, `AcceptPredictions` and `RejectPredictions` take no resource type and no key. The machine-readable copy agrees: <https://servicereference.us-east-1.amazonaws.com/v1/datazone/datazone.json>.
  - *The Python→YAML converter* — `python-to-yaml-dag-converter-mwaa-serverless` (dag-factory 1.0 target; AWS-provider operators only; no dynamic task mapping): <https://github.com/awslabs/python-to-yaml-dag-converter-mwaa-serverless>.
  - *Serverless workflows in SageMaker Unified Studio* — and the two-way sync ("create workflows in either platform and access them from both"): <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/serverless-workflows.html> and <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/workflows.html>.
  - *The OnDemand Workflows blueprint* — the provisioned-MWAA flavour of the Studio's Workflows tool, refused at Stage 10 step 0.4: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/modify-on-demand-workflows-blueprint.html>.
  - *Serverless visual workflows* (read 2026-10-10) — the portal's editor offers `Python Operator` and `Bash Operator` under *General Purpose*; their files are uploaded in *Settings → Storage → Python/Bash Operator Files*, zipped, stored in an "operator files S3 location" and referenced from the definition; a task's return value is read downstream as `{{<task>.output}}`; "over 80 tasks": <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/serverless-visual-workflows.html>. **Re-read 2026-10-11**: one uploaded file is stored as it is and several are zipped into one archive; only `.py`, `.sh` and `.zip` are accepted, the archive under 250 MB; no folder or existing S3 path is offered as a source; the *Python Callable* is a *File* and a *Function*, with *Op arguments* and *Op kwargs*; its dependency recipe, `pip install --target ./package`, carries no platform flag. **Re-read 2026-11-21**: its section *Import SageMaker Pipelines*, converting a pipeline in the account into a workflow once, in IAM domains alone (`docs/SMUS.md`, the workflow surface); the user guide's release notes date it 2026-06-04: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/release-notes.html>.
  - *A serverless visual workflow, worked* — the portal's `S3 Key Sensor` task on a file under the project's `shared/` storage, then a Glue job and a notebook task, with the trigger left on *Manual only*: <https://aws.amazon.com/blogs/big-data/orchestrating-data-processing-tasks-with-a-serverless-visual-workflow-in-amazon-sagemaker-unified-studio/>.
  - *SageMaker network isolation* (read 2026-10-10) — an isolated container makes no outbound call, S3 included, and receives no AWS credentials; SageMaker downloads inputs and uploads outputs with the execution role, through the job's subnet when a VPC is set. The page names training jobs and models; the processing API carries the same `EnableNetworkIsolation` field: <https://docs.aws.amazon.com/sagemaker/latest/dg/mkt-algo-model-internet-free.html>.
  - *Processing inputs and outputs* (read 2026-10-10) — a `ProcessingInput` downloads an S3 URI into a container path and a `ProcessingOutput` uploads a container path to an S3 URI; both container paths must begin with `/opt/ml/processing/`, the rest of the name is the caller's, and symlinks are not followed on upload: <https://docs.aws.amazon.com/sagemaker/latest/dg/byoc-input-and-output.html>.
  - *A non-root processing container and `/opt/ml/processing/output`* — a user report that an image running as UID 1000 could not write the output mount in a cloud run, open with no answer (read 2026-10-10); the house image runs as `sagemaker-user`, and Stage 6i measured the same refusal on 2026-10-11, with `sudo chown` as the way through: <https://github.com/aws/sagemaker-python-sdk/issues/4764>.
  - *The dependencies of 6i's `awsds-demo-deps`* (read 2026-10-11 from PyPI's JSON API, to pick one pure-Python package and one extension module absent from the house environment): `msgspec` 0.22.0 publishes a `cp313` wheel tagged `manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64`, 230,472 bytes, <https://pypi.org/pypi/msgspec/json>; `petl` 1.7.29 publishes one `py3-none-any` wheel, <https://pypi.org/pypi/petl/json>.
  - *Step Functions Standard vs Express* — Express supports no `.sync` pattern and caps at 5 minutes, which is what makes design B Standard: <https://docs.aws.amazon.com/step-functions/latest/dg/choosing-workflow-type.html>.
  - *Step Functions logging* — `LoggingConfiguration`, the ten `logs:*` delivery actions on `Resource: "*"`, the `/aws/vendedlogs/states` prefix against the 5 120-character resource-policy limit and the ten-policies-per-Region quota: <https://docs.aws.amazon.com/step-functions/latest/dg/cw-logs.html>.
  - *Step Functions `.sync` integrations* — ECS (`StepFunctionsGetEventsForECSTaskRule` + scoped `PassRole`): <https://docs.aws.amazon.com/step-functions/latest/dg/connect-ecs.html>; Glue (polling, no managed rule): <https://docs.aws.amazon.com/step-functions/latest/dg/connect-glue.html>; SageMaker (training/transform rules + conditioned `PassRole`): <https://docs.aws.amazon.com/step-functions/latest/dg/connect-sagemaker.html>.
  - *Step Functions error handling* (`Retry`/`Catch`, the predefined error names): <https://docs.aws.amazon.com/step-functions/latest/dg/concepts-error-handling.html>; *execution-status events to EventBridge* (Standard only — B's failure rule): <https://docs.aws.amazon.com/step-functions/latest/dg/eventbridge-integration.html> and <https://docs.aws.amazon.com/eventbridge/latest/ref/events-ref-states.html>.
  - *EventBridge Scheduler* — what it is, and AWS's own recommendation of it over legacy scheduled rules: <https://docs.aws.amazon.com/scheduler/latest/UserGuide/what-is-scheduler.html> and <https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-create-rule-schedule.html>; templated targets (`states:StartExecution`, the `scheduler.amazonaws.com` execution role): <https://docs.aws.amazon.com/scheduler/latest/UserGuide/managing-targets-templated.html>; cron/timezone/DST semantics: <https://docs.aws.amazon.com/scheduler/latest/UserGuide/schedule-types.html>.
  - *Terraform resources for design B*: <https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/sfn_state_machine> and <https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/scheduler_schedule>.
  - *Model Registry cross-account deployment* — the model-package-group resource policy, the ECR repository policy, the artifact S3/KMS, and the requirement that training `OutputDataConfig` name a KMS key: <https://docs.aws.amazon.com/sagemaker/latest/dg/model-registry-deploy.html>; *approval statuses and `UpdateModelPackage`*: <https://docs.aws.amazon.com/sagemaker/latest/dg/model-registry-approve.html>; *the `SageMaker Model Package State Change` EventBridge event* (duplicates possible; read again 2026-10-18 for step 5.3's message: `resources` holds the package ARN, `detail` its `ModelPackageGroupName`, `ModelPackageVersion`, `ModelPackageArn`, `ModelPackageStatus`, `ModelApprovalStatus` and `UpdatedModelPackageFields`): <https://docs.aws.amazon.com/sagemaker/latest/dg/automating-sagemaker-with-eventbridge.html>.
  - *Serving shapes priced against D11/D12* — batch transform (per-job instances): <https://docs.aws.amazon.com/sagemaker/latest/dg/batch-transform.html>; Serverless Inference (scales to zero, no VPC configuration): <https://docs.aws.amazon.com/sagemaker/latest/dg/serverless-endpoints.html>.
  - *Prices measured for this pass* (Lesson 6, the bulk API): Step Functions <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonStates/current/us-west-2/index.json>, EventBridge/Scheduler <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSEvents/current/us-west-2/index.json>, and the SageMaker serving rows of `docs/PRICING.md` §8 <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonSageMaker/current/us-west-2/index.json>.

- `terraform-aws-sagemaker-unified-studio` - the official aws-ia module for provisioning SageMaker Unified Studio (domain + IAM via the aws provider, project profiles/blueprints/projects via awscc) (D26): <https://github.com/aws-ia/terraform-aws-sagemaker-unified-studio>.

- Announcement of Terraform support for SageMaker Unified Studio (2026-07): <https://aws.amazon.com/about-aws/whats-new/2026/07/amazon-sagemaker-unified-studio-terraform/>.

- The SageMaker Unified Studio CI/CD CLI, `aws-smus-cicd-cli` (read 2026-10-13): a `manifest.yaml` names an application (`applicationName`), its content (`storage`, `git`, `workflows`, `quicksight`) and its stages, each stage one SMUS project whose `{proj.connection...}` placeholders resolve at deploy time; `bundle` packages an immutable artifact, `deploy` writes it to a stage and `test` validates it; Identity Center domains need extra one-time setup: <https://github.com/aws/CICD-for-SageMakerUnifiedStudio>. Announced 2026-04-23: <https://aws.amazon.com/about-aws/whats-new/2026/04/amazon-smus-ci-cd-cli/>. The manifest schema at commit `3418ae1` (2026-10-05): `applicationName` and `stages` are the required fields, the name "not a SMUS resource"; `content` is optional, and the minimal manifest is a `storage` entry of code alone, with no workflow: <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/blob/3418ae1b07a99e53d4aea6ab8e9f3a0ece975b29/docs/manifest-schema.md>. The manifest guide separates content from activation, "how to run it (workflows, events, etc.)": <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/blob/3418ae1b07a99e53d4aea6ab8e9f3a0ece975b29/docs/manifest.md>. The README's core concepts make an application the workload deployed and a workflow the orchestration that executes it, at deploy time or at run time: <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/blob/3418ae1b07a99e53d4aea6ab8e9f3a0ece975b29/README.md>. The guide's activation section supports workflows and tests today, with events, CloudFormation and custom methods listed as future. The CLI is the manifest's only reader: `deploy` loads it, uploads the content to the project's S3, creates the workflows in MWAA Serverless and runs the bootstrap actions, so after a deploy no AWS service holds an application: <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/blob/3418ae1b07a99e53d4aea6ab8e9f3a0ece975b29/docs/architecture.md>. `test` runs the Python tests of a folder against the deployed bundle, and `run` starts a workflow: <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/blob/3418ae1b07a99e53d4aea6ab8e9f3a0ece975b29/docs/cli-commands.md>. A bootstrap action runs a workflow (`workflow.run`) or emits EventBridge events whose consumer the manifest does not define: <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/blob/3418ae1b07a99e53d4aea6ab8e9f3a0ece975b29/docs/bootstrap-actions.md>.
- The SageMaker Unified Studio CI/CD feature's own pages (read 2026-10-13 to 2026-10-15, for D41): the overview, the key concepts (an application, its stages as projects, the bundle), the prerequisites, the deployment modes, the current limitations and the sample IAM policy, which lists no `airflow-serverless` action (read again 2026-10-22 for Stage 8 verification xix: 18 entries on `*`, five of them service wildcards): <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/cicd.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/cicd-key-concepts.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/cicd-prerequisites.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/cicd-deployment-modes.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/cicd-current-limitations.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/cicd-sample-iam-policy.html>. The manifest schema and guide at `main`, the versions the lab's 1.0.9 reads: <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/blob/main/docs/manifest-schema.md> and <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/blob/main/docs/manifest.md>. Adding a member to a project, the step that lets an identity call the CLI against it: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/add-project-members.html>; the Identity Center domain's project setup in the administrator guide: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/setup-projects-idc-based-domains.html>. AWS's blog on AIOps with Unified Studio projects, part 2, the CLI in a pipeline: <https://aws.amazon.com/blogs/machine-learning/automate-aiops-with-sagemaker-unified-studio-projects-part-2-technical-implementation/>.
- The CI/CD CLI's 1.0.9 wheel, read in its code (2026-10-15, for Stage 10 step 2.2): `bundle` reads a `content.storage` item from the manifest's folder when the item names no connection and downloads it from the stage's project storage when it names one, and `--local` only changes the default stage's name (`smus_cicd/cli.py`, `smus_cicd/commands/bundle.py`); `deploy` takes a connection-less item from the manifest's folder and reads a bundle archive only for an item that names a connection, a `git` source, a catalog export or notebooks (`smus_cicd/commands/deploy.py`, `smus_cicd/helpers/bundle_storage.py`); a workflow's `{env.VAR}` is written as `{{ params.VAR }}`, filled only by the `OverrideParameters` of a run the CLI starts from the stage's `environment_variables`, and a `${VAR}` in a workflow's YAML is left as written (`smus_cicd/helpers/context_resolver.py`, `smus_cicd/workflows/operations.py`); `bundle` builds nothing, copying each `include` path and only warning when one is missing, adds no `manifest.yaml` of its own, defaults to the `DEV` stage, and looks up the stage's project in DataZone even for local items, going on without its connections when the lookup fails (`smus_cicd/commands/bundle.py`, `smus_cicd/helpers/utils.py`): <https://pypi.org/project/aws-smus-cicd-cli/1.0.9/>.
- The CI/CD CLI's 1.0.9 code and pages, read again 2026-10-17 for Stage 18's step 0.1 and its questions viii and ix: `run` starts the named workflow in every stage it targets, all of them when `--targets` names none, `destroy` removes what the manifest declares and, with `project.create: true`, the project, and `workflow.create` scans the project's whole storage root (`smus_cicd/commands/run.py`, `smus_cicd/helpers/destroy_validator.py`, `smus_cicd/helpers/project_manager.py`, `smus_cicd/commands/deploy.py`); the repository's README, which lets a project host one application or several, its quickstarts, which deploy several into one project, and its rollback guide, which calls `project.create: false` the typical production setup: <https://github.com/aws/CICD-for-SageMakerUnifiedStudio>. The user guide's pages on the CLI's commands, on stages in other Regions and accounts, on its integrations and resources, and on a project: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/cicd-cli-commands.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/cicd-cross-region-cross-account.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/cicd-integration.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/cicd-additional-resources.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/projects.html>. AWS's Big Data blog of 2026-05-21, *"Each stage must map to a separate SageMaker Unified Studio project"*: <https://aws.amazon.com/blogs/big-data/automate-deployment-of-data-and-ai-applications-with-amazon-sagemaker-unified-studio-ci-cd-cli/>.
- The quotas that bound applications in one account (read 2026-10-17, for Stage 18 step 5.4): SageMaker Unified Studio's, per account and Region, 1,000 projects and 1,000 environments: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/service-quotas.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/quotas.html>; DataZone's, 1,000 environments and 500 domain units per domain and 5 Git connections per project: <https://docs.aws.amazon.com/datazone/latest/userguide/datazone-limits.html>, <https://docs.aws.amazon.com/general/latest/gr/datazone.html>; MWAA's endpoints and quotas page, which lists no MWAA Serverless quota: <https://docs.aws.amazon.com/general/latest/gr/mwaa.html>.
- Models and endpoints in a SageMaker Unified Studio project (read 2026-10-17, for Stage 18's question ix): a registered model deployed from a notebook, a foundation model's sample notebook, and MLflow in a project: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/manage-registered-models.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/deploy-foundation-models.html>, <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/use-mlflow-experiments.html>; an MLflow model deployed to an endpoint through Model Builder, in the SageMaker AI guide: <https://docs.aws.amazon.com/sagemaker/latest/dg/mlflow-track-experiments-model-deployment.html>; AWS's ModelOps series, part 1 (one project per use case, three SDLC workspaces each) under its old and its new address, and part 2's sample repository (the endpoint provisioned by CDK from a GitHub Actions workflow): <https://aws.amazon.com/blogs/machine-learning/automate-aiops-with-amazon-sagemaker-unified-studio-projects-part-1-solution-architecture/>, <https://aws.amazon.com/blogs/machine-learning/automate-modelops-with-amazon-sagemaker-unified-studio-projects-part-1-solution-architecture/>, <https://github.com/aws-samples/sample-smus-aiops>.
- MWAA Serverless's API, the calls a chain's state machine and the release job make (read 2026-10-15, for D41 and Stage 10 steps 3.5 and 4.2): `CreateWorkflow`, `StartWorkflowRun`, which takes a `ClientToken`, a `WorkflowVersion` and `OverrideParameters`, and the run detail with its `Status`: <https://docs.aws.amazon.com/mwaa-serverless/latest/APIReference/API_CreateWorkflow.html>, <https://docs.aws.amazon.com/mwaa-serverless/latest/APIReference/API_StartWorkflowRun.html>, <https://docs.aws.amazon.com/mwaa-serverless/latest/APIReference/API_WorkflowRunDetail.html>. Provisioned workflows in the Unified Studio guide, the shape the estate denies: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/provisioned-workflows.html>. The PrivateLink support list, where MWAA Serverless has no endpoint, so a worker reaches no API: <https://docs.aws.amazon.com/vpc/latest/privatelink/aws-services-privatelink-support.html>. The launch post: <https://aws.amazon.com/blogs/big-data/introducing-amazon-mwaa-serverless/>. A hands-on reading of the management UI, and two updates, the EventBridge events and the new operators with the workflow trigger: <https://dev.classmethod.jp/articles/amazon-mwaa-serverless-management-ui-hands-on/>, <https://dev.classmethod.jp/articles/update-amazon-mwaa-serverless-eventbridge-events/>, <https://dev.classmethod.jp/en/articles/update-amazon-mwaa-serverless-new-operators-workflow-trigger/>. The Amazon provider's MWAA Serverless operators and their announcement: <https://airflow.apache.org/docs/apache-airflow-providers-amazon/stable/operators/mwaa_serverless.html>, <https://aws.amazon.com/about-aws/whats-new/2026/07/apache-airflow-operators-amazon-sagemaker-unified-studio-workflows/>.
- The chain layer's pieces (read 2026-10-15, for Stage 10 steps 3.4-3.7): Step Functions' SDK integrations, the form a state machine calls `startWorkflowRun` in: <https://docs.aws.amazon.com/step-functions/latest/dg/supported-services-awssdk.html>; EventBridge Scheduler's universal targets, the form a schedule starts a machine in: <https://docs.aws.amazon.com/scheduler/latest/UserGuide/managing-targets-universal.html>; EventBridge's targets, which list no MWAA Serverless workflow, and the custom bus's subscribers and universal targets, with the post on the enhanced custom buses: <https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-targets.html>, <https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-custom-bus-subscribers.html>, <https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-custom-bus-universal-targets.html>, <https://aws.amazon.com/blogs/aws/introducing-enhanced-custom-event-buses-in-amazon-eventbridge-for-enterprise-scale-event-driven-applications/>. AWS's prescriptive guidance on data engineering in the platform perspective and on automation and access control, read for the layer's shape: <https://docs.aws.amazon.com/prescriptive-guidance/latest/aws-caf-platform-perspective/data-eng.html>, <https://docs.aws.amazon.com/prescriptive-guidance/latest/modern-data-centric-use-cases/automation-access-control.html>.

- Upgrading Amazon DataZone domains to SageMaker unified domains - the `domainVersion` V1/V2 distinction: <https://docs.aws.amazon.com/datazone/latest/userguide/upgrade-domain.html>.

- AWS Step Functions: <https://docs.aws.amazon.com/step-functions/latest/dg/welcome.html>.

- The CI/CD CLI and the workflow service, read 2026-10-18 for `docs/plan/upstream-releases.md`: the
  CLI's releases and its PyPI history, where 1.0.9 is the latest, and its open issues and specification
  PR: <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/releases>,
  <https://pypi.org/pypi/aws-smus-cicd-cli/json>,
  <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/issues/318>,
  <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/issues/355>,
  <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/pull/289>; the 1.0.9 sdist, read for the
  network and key fallback (`helpers/datazone.py`, `bootstrap/handlers/workflow_create_handler.py`,
  `helpers/airflow_serverless.py`) and for `project.name` (`application/application_manifest.py`):
  <https://pypi.org/project/aws-smus-cicd-cli/1.0.9/>; Step Functions' integration release history and
  its post on integrations added with no announcement:
  <https://docs.aws.amazon.com/step-functions/latest/dg/awssdk-release-history.html>,
  <https://aws.amazon.com/about-aws/whats-new/2026/06/aws-step-functions-integrations/>; MWAA
  Serverless's model in botocore and the `AmazonMWAA` offer of 2026-09-11:
  <https://github.com/boto/botocore/blob/develop/botocore/data/mwaa-serverless/2024-07-26/service-2.json>,
  <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonMWAA/current/us-west-2/index.json>.

- The CI/CD CLI and the workflow service, read 2026-11-13 for `docs/plan/upstream-releases.md`. The CLI: PyPI,
  where 1.0.9 is the latest; the comparison of `v1.0.9` with `main` (`cdb8e3c18f`), 82 commits in one example's
  `requirements.txt`; and the `src/` tree, `27dafefa86` at both, read at `main` for the domain lookup, the
  network and key fallback, the catalog import, the manifest's schema and `deploy`'s catalog summary:
  <https://pypi.org/pypi/aws-smus-cicd-cli/json>,
  <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/compare/v1.0.9...main>,
  <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/tree/cdb8e3c18f37ea8c147bf3b92ac7957ac54568f1/src/smus_cicd>;
  its open PR for deploys from `content.git`, whose diff rewrites the workflow scan's prefixes, and the issues
  and the specification PR beside it: <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/pull/369>,
  <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/issues/413>,
  <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/issues/355>,
  <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/issues/318>,
  <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/pull/289>. MWAA Serverless: the guide's document
  history and its pages on environment variables, on connections and variables, on custom code and operators
  and on the Airflow UI:
  <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/doc-history.html>,
  <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/workflows-environment-variables.html>,
  <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/connections.html>,
  <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/custom-code-operators.html>,
  <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/workflows-airflow-ui.html>; its
  announcements of connections and variables, of custom and provider operators and of DuckDB operators:
  <https://aws.amazon.com/about-aws/whats-new/2026/11/mwaa-serverless-connections-variables/>,
  <https://aws.amazon.com/about-aws/whats-new/2026/11/mwaa-serverless-custom-operators/>,
  <https://aws.amazon.com/about-aws/whats-new/2026/11/amazon-mwaa-serverless-duckdb-operators/>; its model in
  botocore at `1.44.2`, with `Environment` and `CreateAirflowUiUrl`:
  <https://github.com/boto/botocore/blob/1.44.2/botocore/data/mwaa-serverless/2024-07-26/service-2.json>. The
  Amazon provider at 9.38.0, the version the guide lists on the worker, against 9.32.0: the Glue and SageMaker
  hooks identical, `GlueJobOperator` raising on a run that ends `STOPPED`:
  <https://github.com/apache/airflow/blob/providers-amazon/9.38.0/providers/amazon/src/airflow/providers/amazon/aws/operators/glue.py>,
  <https://github.com/apache/airflow/blob/providers-amazon/9.38.0/providers/amazon/src/airflow/providers/amazon/aws/operators/sagemaker.py>,
  <https://github.com/apache/airflow/blob/providers-amazon/9.38.0/providers/amazon/src/airflow/providers/amazon/aws/hooks/glue.py>,
  <https://github.com/apache/airflow/blob/providers-amazon/9.38.0/providers/amazon/src/airflow/providers/amazon/aws/hooks/sagemaker.py>.

- The CI/CD CLI's domain lookup and a space's `PATH` (read 2026-10-26, for [Stage 8](plan/stages/stage-08-cicd-pipelines.md)
  decision 22's remedy and `examples/app-etl/scripts/dev-cli.sh`). The 1.0.9 wheel, its sha256 the house
  lock's (`bd7258c0…4903`): `get_domain_id_by_name` lists domains through `resolve_domain_id`, every
  caller reaches it through the module (`helpers/datazone.py`, `helpers/project_manager.py`,
  `bootstrap/handlers/workflow_create_handler.py`, `helpers/context_resolver.py`), and `--version` prints
  `aws-smus-cicd-cli <version>`: <https://pypi.org/pypi/aws-smus-cicd-cli/1.0.9/json>. The SageMaker
  Distribution 4.5.2's `ENV PATH` (`/opt/conda/bin` after `/etc/sagemaker-inference-server`), its start
  scripts, each running `micromamba activate base` before its server, `apply_patches.sh` (`pip show`
  before the entrypoint's activation), the supervisord program and the server's
  `terminado_settings`, `shell_command: ["/bin/bash"]`:
  <https://raw.githubusercontent.com/aws/sagemaker-distribution/main/build_artifacts/v4/v4.5/v4.5.2/Dockerfile>,
  <https://raw.githubusercontent.com/aws/sagemaker-distribution/main/build_artifacts/v4/v4.5/v4.5.2/dirs/usr/local/bin/entrypoint-sagemaker-ui-jupyter-server>,
  <https://raw.githubusercontent.com/aws/sagemaker-distribution/main/build_artifacts/v4/v4.5/v4.5.2/dirs/usr/local/bin/start-sagemaker-ui-jupyter-server>,
  <https://raw.githubusercontent.com/aws/sagemaker-distribution/main/build_artifacts/v4/v4.5/v4.5.2/dirs/usr/local/bin/entrypoint-sagemaker-ui-code-editor>,
  <https://raw.githubusercontent.com/aws/sagemaker-distribution/main/build_artifacts/v4/v4.5/v4.5.2/dirs/usr/local/bin/start-sagemaker-ui-code-editor>,
  <https://raw.githubusercontent.com/aws/sagemaker-distribution/main/build_artifacts/v4/v4.5/v4.5.2/dirs/etc/patches/apply_patches.sh>,
  <https://raw.githubusercontent.com/aws/sagemaker-distribution/main/build_artifacts/v4/v4.5/v4.5.2/dirs/etc/supervisor/conf.d/supervisord-sagemaker-ui.conf>,
  <https://raw.githubusercontent.com/aws/sagemaker-distribution/main/build_artifacts/v4/v4.5/v4.5.2/dirs/etc/sagemaker-ui/jupyter/server/jupyter_server_config.py>.
  libmamba's activation at `micromamba-1.5.11`, the distribution's floor, and at `main`: the first
  activation puts the prefix's `bin` ahead of the existing `PATH`, a reactivation removes it and puts it
  first again, and the script exports `PATH` before it sources `etc/conda/activate.d/*.sh` in sorted order:
  <https://raw.githubusercontent.com/mamba-org/mamba/micromamba-1.5.11/libmamba/src/core/activation.cpp>,
  <https://raw.githubusercontent.com/mamba-org/mamba/main/libmamba/src/core/activation.cpp>. The micromamba
  image the distribution starts from: `SHELL ["/usr/local/bin/_dockerfile_shell.sh"]`, which activates
  only when `MAMBA_DOCKERFILE_ACTIVATE` is `1`, and `ENTRYPOINT ["/usr/local/bin/_entrypoint.sh"]`:
  <https://raw.githubusercontent.com/mamba-org/micromamba-docker/main/debian.Dockerfile>,
  <https://raw.githubusercontent.com/mamba-org/micromamba-docker/main/_dockerfile_shell.sh>,
  <https://raw.githubusercontent.com/mamba-org/micromamba-docker/main/_activate_current_env.sh>.
  The report of the lookup, opened by the user from PR #269's draft the same day (open at 18:25:19 UTC):
  <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/issues/413>.

- The CI/CD CLI's stages and AWS accounts (read 2026-11-13, for the user's question whether the tool
  presupposes an account per stage; `main` at `cdb8e3c18f`, 82 commits after `v1.0.9`, still the latest
  release). A stage maps to a project, and stage projects may sit in different domains, accounts and
  Regions: <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/blob/main/README.md>. The topologies
  named are independent projects in one domain and in different domains, with dev and test in one
  account and prod in another as a use case:
  <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/blob/main/docs/architecture.md>. The reference
  manifest holds `test` and `prod` as projects of one domain in one Region, and the prerequisite is an
  AWS account with admin access:
  <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/blob/main/docs/getting-started/admin-quickstart.md>.
  The pipeline templates take a role per stage, their environments named `dev-aws-account`,
  `test-aws-account` and `prod-aws-account`:
  <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/blob/main/docs/github-actions-integration.md>,
  <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/blob/main/git-templates/README.md>,
  <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/blob/main/.github/workflows/smus-multi-env-reusable.yml>.
  The end-to-end example runs its stages in one account under one domain tag, with the stage in each
  physical name (`bank_mktg_<stage>`), and moves a stage to its own account by the environment and role
  its job assumes, the manifest and the commands unchanged:
  <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/blob/main/examples/end-to-end-data-ml-pipeline/README.md>,
  <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/blob/main/examples/end-to-end-data-ml-pipeline/examples/mlops-pipeline/manifest.yaml>.
  The catalog example's stages differ by domain tag and Region variable under one `${AWS_ACCOUNT_ID}`:
  <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/blob/main/examples/catalog-import-export/manifest.yaml>.
  One account and Region hold one Glue Data Catalog, so there the catalog guide's premise, the same
  physical names in every stage (the entry of 2026-10-28), leaves the stages one table between them, and
  the example's stage-named databases, which keep them apart, are names the import does not match. The
  code reads no account from the manifest: `create_client` gives boto3 no credentials
  (`helpers/boto3_client.py`), `resolve_domain_id` lists the caller's domains (`helpers/datazone.py`),
  `${AWS_ACCOUNT_ID}` is the caller's from STS (`helpers/utils.py`), and GitHub's code search finds
  `assume_role` in no file of `src`. The same search
  finds `"associated account"`, `"account association"` and `"domain account"` in no file of the
  repository, and `"cross-account"` in four. AWS's pages: a stage maps to a separate project and domain,
  stages can be in different accounts and Regions, and each target's credentials are provided at deploy
  time through IAM roles, OIDC federation or environment variables; the overview names an independent
  project per stage, and the prerequisites and the limitations name no account:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/cicd-key-concepts.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/cicd-cross-region-cross-account.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/cicd.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/cicd-prerequisites.html>,
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/cicd-current-limitations.html>.

- **The aws provider's state machine validation (read 2026-10-24, for [Stage 10](plan/stages/stage-10-orchestration-promotion.md)
  step 1.5 and Stage 8's deploy roles).** `aws_sfn_state_machine` registers `stateMachineDefinitionValidate`
  in its `CustomizeDiff`; when the definition is new or changed it calls `ValidateStateMachineDefinition`
  and returns any error, an access denial included, so the deploy role needs
  `states:ValidateStateMachineDefinition`, an action with no resource type, for every plan that creates or
  changes a machine:
  <https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/v6.70.0/internal/service/sfn/state_machine.go>.

- **Step Functions' `StartExecution` and an execution's name (read 2026-11-16, for
  [Stage 19](plan/stages/stage-19-smus-native-data-product.md) release F's `staging-test`).** On a Standard
  machine a name and input equal to a running execution's return that execution; a closed execution's name
  returns `400 ExecutionAlreadyExists`, reusable 90 days after the close, so a retried job that names its
  executions after the pipeline is refused:
  <https://docs.aws.amazon.com/step-functions/latest/apireference/API_StartExecution.html>.

- **dbt in a workflow and its lineage in the catalog, AWS's own material (read 2026-11-16, for
  [Stage 20](plan/stages/stage-20-dbt-lineage.md) question 4 and decisions 2 to 5).** The Big Data Blog's
  post of 2025-06-24: dbt on Amazon Redshift run with `dbt-ol run`, *"just a wrapper on top of the standard
  `dbt run` command"*; an HTTP transport to a proxy of API Gateway, SQS and a Lambda that may transform an
  event before it posts it to the domain, the post's Airflow example needing the `name` and `namespace` of
  its inputs and outputs changed; OpenLineage's own transport to the domain for *"cases where you don't
  need additional controls on your OpenLineage event stream"*; the sample *"uses a public API endpoint with
  no authentication or authorization mechanism"*:
  <https://aws.amazon.com/blogs/big-data/capture-data-lineage-from-dbt-apache-airflow-and-apache-spark-with-amazon-sagemaker/>.
  The announcements: the transport `AmazonDataZoneTransport` contributed to OpenLineage (2025-06-26), the
  aggregated view of the graph with `QueryGraph` (2026-03-17, read 2026-11-08), and lineage in IAM-based
  domains with `DeleteLineageEvent` (2026-07-07):
  <https://aws.amazon.com/about-aws/whats-new/2025/06/amazon-sagemaker-custom-transport-openlineage-community-lineage-capabilities>,
  <https://aws.amazon.com/about-aws/whats-new/2026/03/amazon-sagemaker-unified-studio-aggregated-lineage/>,
  <https://aws.amazon.com/about-aws/whats-new/2026/07/amazon-sagemaker-data-lineage-iam-domain>.
  The Amazon MWAA guide's dbt page, written for provisioned MWAA: a startup script builds a virtual
  environment with `dbt-core==1.9.4`, `dbt-redshift==1.9.1` and `dbt-postgres==1.9.0`, and a `BashOperator`
  copies the project from the `dags` folder to `/tmp` and runs `dbt run` there; no word on lineage or on
  MWAA Serverless:
  <https://docs.aws.amazon.com/mwaa/latest/userguide/samples-dbt.html>.
  The MWAA Serverless guide's page on custom code, read again under the URL the entry of 2026-11-13 holds:
  *"Operators from Apache Airflow provider packages that aren't pre-installed, such as the HTTP, Snowflake,
  or dbt providers."*; *"The pre-installed version takes precedence."*; a package built with `pip install`
  under `--platform manylinux2014_x86_64 --python-version 3.12 --only-binary=:all:`; no operator named for
  dbt Core and no word on OpenLineage.

- **awslabs' `runner-dbt-aws-airflow` and AWS's posts on `dbt-glue` (read 2026-11-16, for
  [Stage 20](plan/stages/stage-20-dbt-lineage.md) decisions 1 (c), 2 (d) and 5).** The runner, 1.0.0:
  Airflow operators that run dbt in a Glue Spark job, a Glue interactive session, a Glue Python shell job,
  EMR Serverless or an EMR step; it names MWAA and not MWAA Serverless; its `[lineage]` extra pins
  `openlineage-python==1.50.0` and `openlineage-dbt==1.50.0`, wraps `dbt` in `dbt-ol` and posts to the
  domain; *"Any failure in the OL pipeline is logged but does NOT change dbt's exit code"*; no renaming of
  a dataset toward an asset's identifier:
  <https://awslabs.github.io/runner-dbt-aws-airflow/>,
  <https://awslabs.github.io/runner-dbt-aws-airflow/concepts/lineage/>.
  The Big Data Blog's posts of 2022-04-21 and 2023-11-29: `dbt-glue`, built by AWS Professional Services
  with dbt Labs, runs Spark SQL on Glue interactive sessions over the Glue Data Catalog, with Hudi, Delta
  Lake and Iceberg and Lake Formation's permissions; a "trusted" adapter, *"not maintained by dbt Labs"*:
  <https://aws.amazon.com/blogs/big-data/build-your-data-pipeline-in-your-aws-modern-data-platform-using-aws-lake-formation-aws-glue-and-dbt-core>,
  <https://aws.amazon.com/blogs/big-data/build-and-manage-your-modern-data-stack-using-dbt-and-aws-glue-through-dbt-glue-the-new-trusted-dbt-adapter>.

- **dbt's own pages (read 2026-11-16, for [Stage 20](plan/stages/stage-20-dbt-lineage.md) question 2 and
  decisions 1 and 6).** The artifacts: `manifest.json`, written by every command that parses the project,
  holds `parent_map`, *"the first-order parents of each resource"*, and `child_map`, and the page (updated
  2026-09-08) never uses the word lineage; `run_results.json` and `catalog.json` sit beside it:
  <https://docs.getdbt.com/reference/artifacts/manifest-json>,
  <https://docs.getdbt.com/reference/artifacts/dbt-artifacts>.
  Column-level lineage (updated 2026-10-01): in the hosted platform's Catalog, *"Requires an Enterprise or
  Enterprise+ plan with Catalog access"*, or locally with dbt v2, *"Requires strict static analysis"*; the
  page names no dbt Core:
  <https://docs.getdbt.com/docs/explore/column-level-lineage>.
  The versions (updated 2026-10-23): v1.12, released 2026-07-16, in active support until 2027-07-15; v1.11,
  released 2025-12-19, in critical support until 2026-12-18; v2.0, released 2026-09-14; *"If your
  organization has a strict requirement for an Apache 2.0 licensed runtime, install dbt OSS instead."*:
  <https://docs.getdbt.com/docs/dbt-versions/core>.
  dbt v2's supported features (updated 2026-10-29) name BigQuery, Databricks, Redshift, Snowflake,
  ClickHouse, Apache Spark and DuckDB, and no Athena:
  <https://docs.getdbt.com/docs/fusion/supported-features>.
  The adapters for AWS: `dbt-athena`, maintained by dbt Labs (updated 2026-09-08); its configurations
  (updated 2026-10-22), where under a workgroup with a default output location `s3_data_naming` *"ignores
  any configured buckets and uses the location configured in the workgroup"* and *"dbt doesn't manage Lake
  Formation permissions"*; Iceberg on AWS (updated 2026-09-25), through `dbt-athena` and Athena engine
  version 3, as table and incremental materializations; `dbt-glue`, *"Maintained by: Community"*, *"dbt
  support: Not Supported"*:
  <https://docs.getdbt.com/docs/core/connect-data-platform/athena-setup>,
  <https://docs.getdbt.com/reference/resource-configs/athena-configs>,
  <https://docs.getdbt.com/docs/build/iceberg/adapters/aws-iceberg-support>,
  <https://docs.getdbt.com/docs/core/connect-data-platform/glue-setup>.

- **OpenLineage's naming, its dbt integration and its released code (read 2026-11-16, for
  [Stage 20](plan/stages/stage-20-dbt-lineage.md) steps 0.9 and 1.3 and decisions 3 to 5).** The naming
  page (documentation version 1.55.0): Athena is `awsathena://athena.{region_name}.amazonaws.com` with
  `{catalog}.{database}.{table}`, AWS Glue `arn:aws:glue:{region}:{account id}` with
  `table/{database name}/{table name}`, Redshift `redshift://{cluster_identifier}.{region_name}:{port}`
  with `{database}.{schema}.{table}`; no naming for a dbt job:
  <https://openlineage.io/docs/spec/naming>.
  The dbt integration's page: `dbt-ol` runs dbt's own subcommands and reads `target/` after dbt ends, or
  dbt's structured logs under `--consume-structured-logs`; `OPENLINEAGE_URL` and `OPENLINEAGE_NAMESPACE`;
  `athena`, `redshift`, `glue` and `duckdb` among its adapters; no word on a failed emission, on
  `send-events` or on dbt v2:
  <https://openlineage.io/docs/integrations/dbt>.
  The released code, the 1.55.0 wheels of 2026-10-29 unpacked (`openlineage-dbt`,
  `openlineage-integration-common`, `openlineage-python`) and the repository at `main`: the wrapper starts
  `dbt` as a subprocess and returns its exit code; an Athena dataset carries a symlink of namespace
  `arn:aws:glue:{region}:{account_id}` and name `table/{database}/{table}`; a Redshift dataset's namespace
  is `redshift://{host}:{port}` from the profile; the transports `amazon_datazone_api` and `transform`;
  `openlineage-sql` 1.55.0's Linux wheels are tagged `manylinux_2_28` alone:
  <https://pypi.org/pypi/openlineage-dbt/1.55.0/json>,
  <https://pypi.org/pypi/openlineage-integration-common/1.55.0/json>,
  <https://pypi.org/pypi/openlineage-python/1.55.0/json>,
  <https://pypi.org/pypi/openlineage-sql/1.55.0/json>,
  <https://github.com/OpenLineage/OpenLineage>.

- **OpenLineage's Spark integration and its Python client's configuration (read 2026-12-03, for
  [`glue-dbt-lineage.md`](plan/runbooks/glue-dbt-lineage.md) §L).** Documentation version 1.55.0. The Spark
  parameters: the transport's default type is `console`; `spark.openlineage.namespace`, *"The default
  namespace to be applied for any jobs submitted"*; `spark.openlineage.appName`;
  `spark.openlineage.columnLineage.datasetLineageEnabled`, default `false`, *"It is recommended to set it
  to `true`"*; `spark.openlineage.facets.<facet name>.disabled`, with `debug`, `spark.logicalPlan` and
  `spark_unknown` disabled by default; no `spark.openlineage.facets.custom_environment_variables`, the
  nearest entry being `spark.openlineage.facets.variables`:
  <https://openlineage.io/docs/integrations/spark/configuration/spark_conf>.
  The transports, `amazon_datazone_api` among them, with `domainId`, `region` (*"If endpointOverride is
  also provided, this value is not used."*) and `endpointOverride`; the page gives no Spark key for the
  last two:
  <https://openlineage.io/docs/integrations/spark/configuration/transport>.
  The circuit breakers, from OpenLineage 1.9.0: `spark.openlineage.circuitBreaker.timeoutInSeconds`,
  *"Timeout for OpenLineage execution"*, no default stated:
  <https://openlineage.io/docs/integrations/spark/configuration/circuit_breaker>.
  The Glue quickstart: the settings as one job parameter, `param1=value1 --conf param2=value2 ... --conf
  paramN=valueN`; *"AWS Glue may ignore the properties if they are specified in the application source
  code."*; no Glue version, no `spark.glue.accountId` and no word on the Glue Data Catalog's names:
  <https://openlineage.io/docs/integrations/spark/quickstart/quickstart_glue>.
  The Python client's configuration: the YAML file named in `OPENLINEAGE_CONFIG`, an `openlineage.yml` in
  the working directory or `~/.openlineage/openlineage.yml`; the constructor's configuration before the
  file's, the file's before the `OPENLINEAGE__` variables'; *"If no configuration is found,
  `ConsoleTransport` is used by default, and events are printed to the console."*; `OPENLINEAGE_DISABLED`
  and `OPENLINEAGE_CLIENT_LOGGING`; *"The `AmazonDataZoneTransport` requires `boto3` package to be
  additionally installed."*, with no word on its credentials or a timeout; the `transform` transport's
  `transformer_class` and `transformer_properties`, *"If transformation fails, event emission will be
  skipped."*; the `composite` transport:
  <https://openlineage.io/docs/client/python/configuration>.
  The dbt integration's page read again: `dbt-ol` is *"a 1:1 drop-in replacement for the standard `dbt`
  command"*; a `START` and a `COMPLETE` or `FAIL` *"for every executed dbt node (model, seed, snapshot, or
  test)"*; `OPENLINEAGE_DBT_JOB_NAME` or `--openlineage-dbt-job-name`; `OPENLINEAGE_CONTEXT`, a JSON
  payload naming a parent job (the URL above).
  AWS's *Automate lineage capture from tools* read again, in its Markdown form, for a sentence per Spark
  setting: `spark.glue.accountId`, *"This account id is used to construct Glue ARN in lineage event."*;
  `spark.openlineage.transport.region` for a domain in another Region; a notebook's `%%configure --name
  {COMPUTE_NAME} -f` cell on `project.spark.compatibility` or `project.spark.fineGrained`; a Visual ETL
  job named `${projectId}.${pathToNotebook}`; EMR Serverless's `spark.jars` naming
  `/usr/share/aws/datazone-openlineage-spark/lib/DataZoneOpenLineageSpark-1.0.jar` (its URL under
  "SageMaker and shared storage").

- **What the worker's archive of dbt can hold (PyPI's JSON and Airflow's constraint file, read 2026-11-16,
  for [Stage 20](plan/stages/stage-20-dbt-lineage.md) steps 0.10 and 0.13 and decisions 2 and 6).**
  dbt-core 1.11.17 (2026-11-06) and 1.12.7 (2026-11-12); `dbt-athena` 1.11.1 (2026-09-07), whose wheel was
  unpacked for its macros and its profile keys; `dbt-redshift` 1.11.2 (2026-11-04); `dbt-duckdb` 1.11.1
  (2026-10-26); `dbt-core-experimental-parser` 2.0.11 (2026-11-03), which dbt-core 1.12.7 requires and
  PyPI holds as a source distribution alone, its build downloading a `manylinux_2_28` wheel from dbt's
  GitHub release; `duckdb` 2.0.0 (2026-10-21), its Linux x86_64 wheels tagged `manylinux_2_27` and
  `manylinux_2_28`:
  <https://pypi.org/pypi/dbt-core/json>, <https://pypi.org/pypi/dbt-athena/1.11.1/json>,
  <https://pypi.org/pypi/dbt-redshift/json>, <https://pypi.org/pypi/dbt-duckdb/json>,
  <https://pypi.org/pypi/dbt-core-experimental-parser/json>, <https://pypi.org/pypi/duckdb/2.0.0/json>.
  Airflow 3.0.6's constraint file for Python 3.12 pins `click==8.2.1`, `protobuf==4.25.8`,
  `sqlparse==0.5.3`, `mmh3==5.2.0`, OpenLineage's packages at 1.37.0 and
  `apache-airflow-providers-dbt-cloud==4.4.2`, against dbt-core 1.11.17's floors `click>=8.3.0`,
  `protobuf>=6.0` and `sqlparse>=0.5.5` and `dbt-athena` 1.11.1's `mmh3<4.2.0`:
  <https://raw.githubusercontent.com/apache/airflow/constraints-3.0.6/constraints-3.12.txt>.

- **dbt and OpenLineage after the lock (PyPI's JSON, dbt's changelogs and its versions page, read 2026-11-17,
  for [Stage 20](plan/stages/stage-20-dbt-lineage.md) step 1.7).** `dbt-athena` 1.11.2 and `dbt-adapters`
  1.24.6, uploaded 2026-11-17, the adapter requiring `dbt-adapters>=1.24.6` and keeping `pyathena<3.35`;
  PyAthena 4.3.0 (2026-11-16); dbt-core 1.12.7 and 1.13.0b1 requiring `dbt-core-experimental-parser`, a
  source distribution alone to 2.0.11; OpenLineage 1.55.0 the latest; dbt-core 1.11.17's changes and
  `dbt-athena` 1.11.2's; the versions page, updated 2026-10-23:
  <https://pypi.org/pypi/dbt-athena/json>, <https://pypi.org/pypi/dbt-athena/1.11.2/json>,
  <https://pypi.org/pypi/dbt-adapters/json>, <https://pypi.org/pypi/dbt-adapters/1.24.6/json>,
  <https://pypi.org/pypi/pyathena/json>, <https://pypi.org/pypi/dbt-core/1.11.17/json>,
  <https://pypi.org/pypi/dbt-core/1.12.7/json>, <https://pypi.org/pypi/dbt-core/1.13.0b1/json>,
  <https://pypi.org/pypi/openlineage-dbt/json>, <https://pypi.org/pypi/openlineage-sql/json>,
  <https://raw.githubusercontent.com/dbt-labs/dbt-core/v1.11.17/.changes/1.11.17.md>,
  <https://raw.githubusercontent.com/dbt-labs/dbt-adapters/stable/dbt-athena/CHANGELOG.md>,
  <https://docs.getdbt.com/docs/dbt-versions/core>.

- **The task cap, a job past it, and a job's network (read 2026-11-16, for
  [Stage 20](plan/stages/stage-20-dbt-lineage.md) steps 0.10, 0.12 and 0.14 and decisions 1, 2 and
  13).** MWAA Serverless's pages, re-read in their Markdown form: the quotas table has two columns,
  Resource and Default, a row *Maximum task execution timeout* of 60 minutes and no word on which quota
  is adjustable beyond *"You can request increases for some quotas, but other quotas can't be
  increased."*; the parameters page caps `execution_timeout` at 3,600 seconds, `retries` at 3 and
  `retry_delay` at 300 seconds and names neither `wait_for_completion` nor a sensor's `mode`,
  `poke_interval` or `timeout`; the operators page lists `GlueJobSensor` and
  `SageMakerProcessingSensor`:
  <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/mwaa-serverless-quotas.html>,
  <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/supported-airflow-parameters.html>,
  <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/operators.html>.
  Airflow's released wheels, read in their code: `apache-airflow-task-sdk` 1.0.6 (2025-08-29), whose
  task runner fails a task for good on `AirflowSensorTimeout` and retries one ended by
  `AirflowTaskTimeout`, and `apache-airflow-providers-amazon` 9.38.0 (2026-10-17), whose
  `SageMakerProcessingOperator` has no `on_kill` and whose `GlueJobOperator` takes
  `resume_glue_job_on_retry`:
  <https://pypi.org/pypi/apache-airflow-task-sdk/1.0.6/json>,
  <https://pypi.org/pypi/apache-airflow-providers-amazon/9.38.0/json>.
  `dbt-glue`, with no release for dbt Core 1.11 (1.10.19 of 2026-02-18, then 1.12.3 and 1.12.4), and
  `dbt-spark` 1.11.0 (2026-07-16), whose `session` extra asks `pyspark`:
  <https://pypi.org/pypi/dbt-glue/json>, <https://pypi.org/pypi/dbt-spark/json>.
  A processing job in a VPC, *"This allows the processing job to connect to resources that exist in
  your VPC."*, on a page that names network isolation nowhere:
  <https://docs.aws.amazon.com/sagemaker/latest/dg/process-vpc.html>. Network isolation, re-read: the
  page names `CreateTrainingJob`, `CreateHyperParameterTuningJob` and `CreateModel` and no processing
  job, *"No AWS credentials are made available to the container runtime environment."* and *"Network
  isolation can be used in conjunction with a VPC."*:
  <https://docs.aws.amazon.com/sagemaker/latest/dg/mkt-algo-model-internet-free.html>.

- **What the Tooling blueprint lets an administrator add to a project role (read 2026-11-16, for the
  user's question on a workflows grant for every project,
  [Stage 20's log](log/log-stage-20-dbt-lineage.md)).** The managed blueprint's page lists ten
  parameters, `enableNetworkIsolation` among them (*"Enables network isolation for training and
  deployed inference containers."*), none adding a policy to a role it creates, and the regional
  parameter `PermissionsBoundaryArn`, whose boundary the service attaches *"to all IAM roles
  provisioned by the Tooling blueprint during project creation"*:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/manage-tooling-blueprint.html>.
  A custom Tooling blueprint's template creates the project role in an Identity Center domain
  (*"your template creates the project role itself"*), and *"You can create a project with a project
  profile that uses a custom Tooling blueprint only by using the API."*:
  <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/tooling-custom-blueprints.html>.
- **A third party's test of lineage in an IAM-based domain (Classmethod, 2026-07-12, read 2026-11-08, for
  [Stage 20](plan/stages/stage-20-dbt-lineage.md) decision 3).** An event posted by hand showed in the
  portal only after a dataset took the namespace `arn:aws:glue:<region>:<account>:table` and the name
  `<database>/<table>`, the ARN of a table that was an asset:
  <https://dev.classmethod.jp/en/articles/20260712-amazon-sagemaker-data-lineage-iam-domain/>.
- **The review of Stage 20's plan for execution (read 2026-11-17, for
  [Stage 20](plan/stages/stage-20-dbt-lineage.md) steps 0.15, 0.16 and 3.4).** PyPI's metadata:
  dbt-core 1.11.16 (2026-10-14) carries the floors of 1.11.17 (2026-11-06), `click>=8.3.0`,
  `protobuf>=6.0` and `sqlparse>=0.5.5`; moto 5.2.5 (2026-10-27), whose server stood for Athena, Glue,
  S3 and STS in the simulation; awscli 1.46.3 (2026-11-05), the newest PyPI carries, which read each
  `aws` command of the plan:
  <https://pypi.org/pypi/dbt-core/1.11.16/json>, <https://pypi.org/pypi/dbt-core/1.11.17/json>,
  <https://pypi.org/pypi/moto/5.2.5/json>, <https://pypi.org/pypi/awscli/1.46.3/json>.
  `awsds-workflows` at the commit the template's pipeline pins, installed from its archive:
  <https://github.com/felipenoris/awsds-workflows/archive/196aceec092649551ed6451796b1c3c7983cfafb.zip>.
  The AWS CLI v2 changelog to 2.40.4: *"Adds support for deleting lineage events in Amazon DataZone."*
  under 2.35.5, `mwaa-serverless` first named under 2.31.38 and DataZone's lineage under 2.17.4:
  <https://raw.githubusercontent.com/aws/aws-cli/v2/CHANGELOG.rst>.

- **MWAA Serverless's operators and pre-installed packages, read again (2026-11-16, for
  [Stage 17](plan/stages/stage-17-sandbox-machine-learning.md) passes 9 and 10).** The operators page,
  in its Markdown form, lists 25 entries whose name starts with `SageMaker`, `SageMakerNotebookOperator`
  under *Analytics* and 24 under *Machine learning*, and 15 that start with `Bedrock`, three guardrail
  operators (create, create version, delete) and four sensors among them. It lists no
  `BedrockBatchInferenceOperator`, no `BedrockCreateEvaluationJobOperator` and no Feature Store or
  MLflow operator, and its one version reference is a link to the Amazon provider's documentation at
  9.38.0:
  <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/operators.html>.
  The page on Python and Bash operators differs between its two forms. The Markdown form's table of
  pre-installed packages holds `apache-airflow` 3.0.6, `apache-airflow-providers-amazon` 9.32.0, `boto3`
  and `botocore` 1.43.1, `dag-factory` 1.0.0, `pyyaml` unpinned, `lz4` 4.4.4 and five AWS cryptography
  packages; the HTML form's holds the Amazon provider at 9.38.0, `apache-airflow-providers-duckdb` 0.2.1
  and `duckdb` 2.0.0, and no cryptography package. Neither lists `mlflow`, `sagemaker` or
  `sagemaker-studio`, and both say a pre-installed package takes precedence over the archive's:
  <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/operators-python-bash-detail.html>.
  The document history holds three entries, the latest of August 17, 2026, *"Python and Bash operator
  support"*:
  <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/doc-history.html>.

- **The Amazon provider's SageMaker and Bedrock operators, in the released code (read 2026-11-16, for
  `SUP-372` and `SUP-373`).** `operators/sagemaker.py`, `operators/bedrock.py` and `hooks/sagemaker.py`
  at the tags `providers-amazon/9.32.0` and `providers-amazon/9.38.0`, the versions the service's page
  names in its two forms: what the transform, model, endpoint, register and pipeline operators call,
  `SageMakerStartPipelineOperator`'s `wait_for_completion` false by default, and what the Bedrock
  invoke, retrieval and guardrail operators call and log. `operators/bedrock.py` holds three AgentCore
  runtime operators at both tags, which the service's page does not list:
  <https://raw.githubusercontent.com/apache/airflow/providers-amazon/9.32.0/providers/amazon/src/airflow/providers/amazon/aws/operators/sagemaker.py>,
  <https://raw.githubusercontent.com/apache/airflow/providers-amazon/9.32.0/providers/amazon/src/airflow/providers/amazon/aws/operators/bedrock.py>,
  <https://raw.githubusercontent.com/apache/airflow/providers-amazon/9.32.0/providers/amazon/src/airflow/providers/amazon/aws/hooks/sagemaker.py>,
  <https://raw.githubusercontent.com/apache/airflow/providers-amazon/9.38.0/providers/amazon/src/airflow/providers/amazon/aws/operators/sagemaker.py>,
  <https://raw.githubusercontent.com/apache/airflow/providers-amazon/9.38.0/providers/amazon/src/airflow/providers/amazon/aws/operators/bedrock.py>,
  <https://raw.githubusercontent.com/apache/airflow/providers-amazon/9.38.0/providers/amazon/src/airflow/providers/amazon/aws/hooks/sagemaker.py>.

- **The CI/CD CLI's documents, its `genai`, `ml/training` and `ml/deployment` examples and its released
  wheel (read 2026-11-16 and 2026-11-17, for
  [Stage 17](plan/stages/stage-17-sandbox-machine-learning.md) decisions 16, 21, 22, 24 and 26 and
  `SUP-374`).** The repository's raw files at `main`; GitHub's tree page refused the fetch.
  - The README and the documents. "Supported AWS Services" lists SageMaker Training, SageMaker
    Pipelines, Feature Store, Model Registry and Batch Transform under Machine Learning, and Amazon
    Bedrock, Bedrock Agents, Bedrock Knowledge Bases and Guardrails under Generative AI; "What Can You
    Deploy?" marks *"Feature Store (future)"* and *"Batch transforms (future)"*; *"A project can host a
    single application or multiple applications depending on your architecture and CI/CD methodology."*;
    the schema comments `storage` as *"Storage content (S3 files, data, models)"*. The examples guide
    deploys the notebooks, ETL and generative AI examples into one project, `test-marketing`, the
    generative AI one under a *"Project-specific IAM role with Bedrock permissions"* with the model a
    stage variable, and gives the two ML examples a project each. No document names AgentCore:
    <https://raw.githubusercontent.com/aws/CICD-for-SageMakerUnifiedStudio/main/README.md>,
    <https://raw.githubusercontent.com/aws/CICD-for-SageMakerUnifiedStudio/main/docs/examples-guide.md>,
    <https://raw.githubusercontent.com/aws/CICD-for-SageMakerUnifiedStudio/main/docs/manifest.md>,
    <https://raw.githubusercontent.com/aws/CICD-for-SageMakerUnifiedStudio/main/docs/manifest-schema.md>,
    <https://raw.githubusercontent.com/aws/CICD-for-SageMakerUnifiedStudio/main/docs/connections.md>,
    <https://raw.githubusercontent.com/aws/CICD-for-SageMakerUnifiedStudio/main/docs/bootstrap-actions.md>,
    <https://raw.githubusercontent.com/aws/CICD-for-SageMakerUnifiedStudio/main/docs/cli-commands.md>,
    <https://raw.githubusercontent.com/aws/CICD-for-SageMakerUnifiedStudio/main/docs/airflow-aws-operators.md>.
  - The `genai` example, `IntegrationTestGenAIWorkflow`: one stage, `test`, the storage items
    `agent-code` and `genai-workflows`, and one task, a notebook run by `SageMakerNotebookOperator`. The
    notebook and its helpers call Amazon Bedrock Agents, create a guardrail, IAM roles, a Lambda
    function, a knowledge base with its ingestion and an OpenSearch Serverless collection; the larger
    helper was read to 39,844 of 126,207 characters. No file names AgentCore:
    <https://raw.githubusercontent.com/aws/CICD-for-SageMakerUnifiedStudio/main/examples/analytic-workflow/genai/manifest.yaml>,
    <https://raw.githubusercontent.com/aws/CICD-for-SageMakerUnifiedStudio/main/examples/analytic-workflow/genai/workflows/genai_dev_workflow.yaml>,
    <https://raw.githubusercontent.com/aws/CICD-for-SageMakerUnifiedStudio/main/examples/analytic-workflow/genai/workflows/bedrock_agent_notebook.ipynb>,
    <https://raw.githubusercontent.com/aws/CICD-for-SageMakerUnifiedStudio/main/examples/analytic-workflow/genai/job-code/utils/bedrock_agent.py>,
    <https://raw.githubusercontent.com/aws/CICD-for-SageMakerUnifiedStudio/main/examples/analytic-workflow/genai/job-code/utils/bedrock_agent_helper.py>,
    <https://raw.githubusercontent.com/aws/CICD-for-SageMakerUnifiedStudio/main/examples/analytic-workflow/genai/job-code/utils/knowledge_base_helper.py>,
    <https://raw.githubusercontent.com/aws/CICD-for-SageMakerUnifiedStudio/main/examples/analytic-workflow/genai/app_tests/test_genai_workflow.py>.
  - The `ml/training` example: one task, a notebook that trains with the SageMaker SDK's `SKLearn`
    estimator on `ml.m5.large`, tracks to an MLflow tracking server through the connection
    `mlflow-server`, registers the model from the run itself through MLflow and copies the archive to
    `ml/output/model-artifacts/latest/output/model.tar.gz`. The manifest holds the stages `dev` and
    `test` and no `prod`, gives `dev` no deployment configuration and creates the MLflow connection in
    `test`:
    <https://raw.githubusercontent.com/aws/CICD-for-SageMakerUnifiedStudio/main/examples/analytic-workflow/ml/training/manifest.yaml>,
    <https://raw.githubusercontent.com/aws/CICD-for-SageMakerUnifiedStudio/main/examples/analytic-workflow/ml/training/workflows/ml_training_workflow.yaml>,
    <https://raw.githubusercontent.com/aws/CICD-for-SageMakerUnifiedStudio/main/examples/analytic-workflow/ml/training/workflows/ml_training_notebook.ipynb>,
    <https://raw.githubusercontent.com/aws/CICD-for-SageMakerUnifiedStudio/main/examples/analytic-workflow/ml/training/code/sagemaker_training_script.py>,
    <https://raw.githubusercontent.com/aws/CICD-for-SageMakerUnifiedStudio/main/examples/analytic-workflow/ml/training/app_tests/test_model_registration.py>.
  - The `ml/deployment` example: the storage item `model-artifacts` names the connection
    `default.s3_shared` and includes `ml/output/model-artifacts`, so `bundle` reads the trained model
    from the `dev` project; `test` and `prod` write it to `ml/bundle/model-artifacts`, and the one task,
    a notebook with `retries: 1`, deletes the endpoints earlier runs left, deploys an endpoint on
    `ml.m5.large`, calls it and deletes nothing at its end. No example trains in `prod`:
    <https://raw.githubusercontent.com/aws/CICD-for-SageMakerUnifiedStudio/main/examples/analytic-workflow/ml/deployment/manifest.yaml>,
    <https://raw.githubusercontent.com/aws/CICD-for-SageMakerUnifiedStudio/main/examples/analytic-workflow/ml/deployment/workflows/ml_deployment_workflow.yaml>,
    <https://raw.githubusercontent.com/aws/CICD-for-SageMakerUnifiedStudio/main/examples/analytic-workflow/ml/deployment/workflows/ml_deployment_notebook.ipynb>,
    <https://raw.githubusercontent.com/aws/CICD-for-SageMakerUnifiedStudio/main/examples/analytic-workflow/ml/deployment/code/inference.py>,
    <https://raw.githubusercontent.com/aws/CICD-for-SageMakerUnifiedStudio/main/examples/analytic-workflow/ml/deployment/app_tests/test_endpoint_deployment.py>.
  - The wheel of 1.0.9 from PyPI (`commands/bundle.py`, `commands/deploy.py`, `helpers/deployment.py`,
    `helpers/bundle_storage.py`): `bundle` reads a storage item that names a connection from the stage's
    project, as its caller, through the `aws` CLI, and neither `bundle` nor `deploy` fails where the
    item is missing:
    <https://pypi.org/project/aws-smus-cicd-cli/1.0.9/>.

- The CI/CD CLI's substitutions guide (read 2026-11-18, for the reading of the CLI's project handling of
  2026-11-17 in [Stage 19](plan/stages/stage-19-smus-native-data-product.md)'s log, `SUP-375`): the
  `{proj.*}` properties a workflow resolves at deployment, `id`, `name`, `domain_id`, `iam_role`,
  `iam_role_arn`, `iam_role_name` and `kms_key_arn`, the connections' under
  `{proj.connection.<name>.<property>}`, and no subnet or security group; unchanged since `487e489185`
  (2026-03-24), `main` at `d768153d57`:
  <https://github.com/aws/CICD-for-SageMakerUnifiedStudio/blob/main/docs/substitutions-and-variables.md>.

- **AWS's path for a trained model, and what loads it (read 2026-11-17, for `TM-33`'s acceptance on
  the condition that the path is AWS's, [Stage 17](plan/stages/stage-17-sandbox-machine-learning.md)
  9.5).**
  - The CI/CD CLI's ML examples, re-read at `main`: `ml/training`'s script saves the model with
    `joblib.dump` as `model.joblib`; `ml/deployment`'s `inference.py` loads it with `joblib.load` in
    `model_fn`; its manifest declares `dev`, `test` and `prod`, the storage item `model-artifacts` on
    `default.s3_shared` including `ml/output/model-artifacts`, and `test` and `prod` writing it to
    `ml/bundle/model-artifacts`, `dev` with no deployment configuration. The URLs are the entry above.
  - joblib's `load`, whose docstring warns that it relies on the pickle module and can execute arbitrary
    Python code, and should never load files from untrusted sources:
    <https://raw.githubusercontent.com/joblib/joblib/main/joblib/numpy_pickle.py>. The documentation's
    persistence page answered 404 at `stable` and at `latest`.
  - SageMaker AI's project templates: the templates register the models in the Model Registry and deploy
    them, and the build, train and deploy template has a manual approval step between staging and
    production; the page does not say that one version reaches both:
    <https://docs.aws.amazon.com/sagemaker/latest/dg/sagemaker-projects-templates-sm.html>.
  - The registry's approval: setting a version `Approved` can initiate CI/CD deployment, and
    `PendingManualApproval` to `Approved` initiates it for the projects' templates:
    <https://docs.aws.amazon.com/sagemaker/latest/dg/model-registry-approve.html>.

- **botocore's service models and the MLflow client, from PyPI (read 2026-11-16 and 2026-11-17, for
  [Stage 17](plan/stages/stage-17-sandbox-machine-learning.md) decisions 18 to 21, 26 and 27 and step
  9.4).** The wheels of botocore 1.43.1, the version of the worker's `boto3`, and of 1.44.4.
  `bedrock-agentcore` holds 54 operations, `InvokeAgentRuntime` and `InvokeHarness` among them, and
  `bedrock-agentcore-control` 115, where `CreateAgentRuntime` takes a container or a
  `codeConfiguration`; a harness's Bedrock model configuration holds no guardrail member. Bedrock holds
  `PutEnforcedGuardrailConfiguration`, `ListEnforcedGuardrailsConfiguration` and
  `DeleteEnforcedGuardrailConfiguration` at both versions. SageMaker: `CreatePipeline` takes a
  definition or its S3 location, `CreateFeatureGroup` an offline store's S3 location and
  `DisableGlueTableCreation`; a model package created in a group takes no tag (*"In this case, you
  cannot supply a tag argument."*), a container definition carries `ModelDataETag`, and
  `UpdateModelPackage` takes no description:
  <https://pypi.org/project/botocore/1.43.1/>, <https://pypi.org/project/botocore/1.44.4/>.
  The MLflow client for a worker's archive, resolved by `uv` on a build host: `mlflow-skinny` 3.10.1 and
  `sagemaker-mlflow` 0.5.0, which `awsds-workflows package-task` wrote with their dependencies as
  15,288,232 bytes, 42 distributions:
  <https://pypi.org/project/mlflow-skinny/3.10.1/>, <https://pypi.org/project/sagemaker-mlflow/0.5.0/>.

## Security, monitoring and cost

- Amazon Macie: <https://docs.aws.amazon.com/macie/latest/user/what-is-macie.html>.

- Amazon Macie endpoints by Region (used to check `sa-east-1` availability): <https://docs.aws.amazon.com/general/latest/gr/macie.html>.

- Managing Macie accounts with AWS Organizations, and the integration steps — the two facts Stage 11
  step 1 is written against: designating the delegated administrator *enables Macie in that account*,
  and auto-enable covers new accounts only — "Turning on this setting doesn't affect existing
  accounts in your organization", which must be added one by one (`create-member` takes the account's
  e-mail; the console flow does not): <https://docs.aws.amazon.com/macie/latest/user/macie-organizations.html>
  and <https://docs.aws.amazon.com/macie/latest/user/accounts-mgmt-ao-integrate.html>.

- Amazon GuardDuty: <https://docs.aws.amazon.com/guardduty/latest/ug/what-is-guardduty.html>.

- GuardDuty S3 Protection — monitors CloudTrail data events for S3 through GuardDuty's own stream
  ("you don't need to explicitly enable or configure S3 data event logging in AWS CloudTrail"), with
  its own 30-day free trial on first enablement; what keeps Stage 11 steps 4 and 5 complementary
  rather than redundant: <https://docs.aws.amazon.com/guardduty/latest/ug/s3-protection.html>.

- AWS Security Hub: <https://docs.aws.amazon.com/securityhub/latest/userguide/what-is-securityhub.html>.

- AWS CloudWatch: <https://aws.amazon.com/pt/cloudwatch/>.
  - *Export log data to Amazon S3* — the export-task procedure, same-account and cross-account (the destination bucket's policy names the `logs` service principal and the source account), SSE-KMS buckets supported, DSSE-KMS not; tasks time out after 24 h. Read 2026-09-08 for 6c decision due 4 (candidate (b)): <https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/S3ExportTasks.html> and the overview <https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/S3Export.html>.
  - *Cross-account subscriptions* — a subscription filter into another account needs a CloudWatch Logs destination in the receiving account (same Region as the log group; the Kinesis/Firehose resource behind it may be elsewhere), with its own access policy. Candidate (a)'s hand-built half: <https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CrossAccountSubscriptions.html>; subscription filters in general: <https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/SubscriptionFilters.html>.
  - *Prices measured for decision due 4* (Lesson 6, the bulk API, `us-west-2`): Firehose <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonKinesisFirehose/current/us-west-2/index.json>, CloudWatch <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonCloudWatch/current/us-west-2/index.json>, EventBridge (offer code `AWSEvents`, not `AmazonEventBridge`) <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSEvents/current/us-west-2/index.json>, Lambda <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSLambda/current/us-west-2/index.json>; the rows are in `docs/PRICING.md`.

- AWS Secrets Manager: <https://docs.aws.amazon.com/secretsmanager/latest/userguide/intro.html>.

- AWS Budgets: <https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html>.

- AWS Cost Anomaly Detection (free, ML-based spend anomaly alerts): <https://docs.aws.amazon.com/cost-management/latest/userguide/manage-ad.html>.

- AWS Well-Architected Machine Learning Lens (the AWS best-practice checklist for ML environments): <https://docs.aws.amazon.com/wellarchitected/latest/machine-learning-lens/machine-learning-lens.html>.

- CloudTrail log file validation (tamper-evident audit trail): <https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-log-file-validation-intro.html>.

- Logging CloudTrail data events — the advanced event selectors Stage 11 step 5 scopes its trails
  with (`resources.type = AWS::S3::Object`, `resources.ARN` starts-with, `readOnly`), and the
  statement that a trail logging *only* data events carries no management copy:
  <https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-data-events-with-cloudtrail.html>.

- Logging CloudTrail network activity events (read 2026-10-11, Stage 6i decision 7) — trails and event
  data stores both take them, `s3.amazonaws.com` is a valid `eventSource`, and `VpceAccessDenied` is the
  only `errorCode`. The page names no endpoint type, so whether a gateway endpoint is covered is not on it:
  <https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-network-events-with-cloudtrail.html>.

- CloudTrail's event history lookup (read 2026-10-21, for the `lookup-events` reads in `aws/`): two
  lookups a second per account and Region, one lookup attribute per call, at most 50 events a page and a
  `NextToken` while more remain. The only `ResourceName` example is a role name, and neither page says
  which spelling an event's resources carry; an `AssumeRole` event's is the role's ARN (`lessons.md`,
  CloudTrail):
  <https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events-cli.html>,
  <https://docs.aws.amazon.com/awscloudtrail/latest/APIReference/API_LookupAttribute.html>.

- CloudTrail record contents (read 2026-11-22, Stage 6e decision 13): `vpcEndpointId` since 1.04 and
  `vpcEndpointAccountId`, the endpoint owner's account, since 1.09, both optional; for events AWS originates
  through a service's VPC the page gives `AWS Internal` or the service name, and the current version is
  1.11 (`AWS_SUPPLEMENT.md` `SUP-426`):
  <https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-record-contents.html>.

- A security write-up on S3 VPC endpoint policies as an oracle for a bucket's account — it reads
  `VpceAccessDenied` network activity events in the requester's trail, from an S3 endpoint that "works
  by adding a route to your VPC's route table", with the bucket in the event's `resources` (read
  2026-10-11, updated 2025-10-30; a third-party reading, not AWS's):
  <https://www.varonis.com/blog/exploiting-vpc-endpoints-for-s3buckets>.

- AWS service events delivered via CloudTrail to EventBridge — the rule-state table Stage 11's alarm
  design rests on: data events are matched by rules in the default `ENABLED` state once a trail logs
  them (the read-only restriction applies to *management* events, which need
  `ENABLED_WITH_ALL_CLOUDTRAIL_MANAGEMENT_EVENTS`):
  <https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-service-event-cloudtrail.html>.

- The channels `threat-model.md`'s `TM-22` to `TM-24` name, read 2026-10-20 for Stage 11:
  - `TM-22`, ODBC and JDBC from a BI tool. The Athena ODBC 2.x driver's `SageMakerBrowserIdc` plugin
    signs in to Identity Center in a browser and exchanges the token for credentials scoped to the
    domain and the project's Athena environment; `SageMakerIam` takes the default credential chain:
    <https://docs.aws.amazon.com/athena/latest/ug/odbc-v2-driver-sagemaker-idc.html>,
    <https://docs.aws.amazon.com/athena/latest/ug/odbc-v2-driver-sagemaker-iam.html>; the release notes
    adding both: <https://docs.aws.amazon.com/athena/latest/ug/odbc-v2-driver-release-notes.html>; the
    JDBC 3.x plugins: <https://docs.aws.amazon.com/athena/latest/ug/jdbc-v3-driver-datazone-idc.html>,
    <https://docs.aws.amazon.com/athena/latest/ug/jdbc-v3-driver-datazone-iamcp.html>. SageMaker Unified
    Studio's pages name the calls, `RedeemAccessToken` trading an Identity Center access token for the
    domain execution role's credentials, which call `GetEnvironmentCredentials`:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/query-with-odbc.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/query-with-jdbc.html>.
  - `TM-23`, the SageMaker Data Agent. The project role needs DataZone's `SendMessage`, `GenerateCode`,
    `StartConversation`, `GetConversation` and `ListConversations`, and an Identity Center domain turns
    the agent off on its configuration page:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/data-agent-security.html>; the
    admin guide's `SageMakerDataAgentDeny` over the five actions, on the page already read for Amazon Q:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/amazonq.html>; geographic
    cross-region inference, `us-east-1`, `us-west-2` and `us-east-2` for a United States domain:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/data-agent-cross-region.html>;
    prompts and generated code used to improve the service unless an AI services opt-out policy covers
    DataZone:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/data-agent-service-improvement.html>;
    the storage page, read again:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/data-agent-data-storage.html>.
  - `TM-24` and the two above, in IAM. The Service Authorization Reference's DataZone page and its
    machine-readable copy: `CreateConnection`, `GetEnvironmentCredentials` (credentials that assume the
    environment user role) and the agent's five actions take no resource type and no condition key, and
    `RedeemAccessToken` is no action:
    <https://docs.aws.amazon.com/service-authorization/latest/reference/list_datazone.html>,
    <https://servicereference.us-east-1.amazonaws.com/v1/datazone/datazone.json>. Glue's pair, where
    `CreateConnection` takes an optional `connectionType` resource beside the required `rootcatalog`:
    <https://docs.aws.amazon.com/service-authorization/latest/reference/list_glue.html>,
    <https://servicereference.us-east-1.amazonaws.com/v1/glue/glue.json>; Glue's resource-ARN page does
    not name that type: <https://docs.aws.amazon.com/glue/latest/dg/glue-specifying-resource-arns.html>.
    DataZone's model in botocore, where the three Iceberg REST types are Glue connection types under
    `props.glueProperties`:
    <https://github.com/boto/botocore/blob/develop/botocore/data/datazone/2018-05-10/service-2.json>. The
    managed policies that grant the calls: `SageMakerStudioProjectRoleMachineLearningPolicy` v45
    (`DataZoneUserPermissions`), `SageMakerStudioProjectUserRolePolicy` v75 (`DataLakeAthenaPermissions`)
    and `SageMakerStudioDomainExecutionRolePolicy` v23 (`GetEnvironmentCredentials`):
    <https://docs.aws.amazon.com/aws-managed-policy/latest/reference/SageMakerStudioProjectRoleMachineLearningPolicy.html>,
    <https://docs.aws.amazon.com/aws-managed-policy/latest/reference/SageMakerStudioProjectUserRolePolicy.html>,
    <https://docs.aws.amazon.com/aws-managed-policy/latest/reference/SageMakerStudioDomainExecutionRolePolicy.html>.

- S3 Object Lock — governance vs. compliance mode, the distinction that decides whether an administrator of the Log Archive account can bypass it (`s3:BypassGovernanceRetention`): <https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html>.

- Configuring S3 Object Lock (enabling it in place on an existing versioned bucket, and applying retention to existing objects with S3 Batch Operations): <https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock-configure.html>.

- AWS Backup Vault Lock (Stage 12): <https://docs.aws.amazon.com/aws-backup/latest/devguide/vault-lock.html>.

- AWS Service Quotas: <https://docs.aws.amazon.com/servicequotas/latest/userguide/intro.html>.

- The pages `./aws/observability.py` (Stage 12 step 10) was written against, read 2026-10-17:
  - CloudWatch's *Notifying users on alarm changes*: the topic policy statement that lets
    `cloudwatch.amazonaws.com` call `SNS:Publish`, narrowed by `aws:SourceArn` and
    `aws:SourceAccount`; the page says nothing about an encrypted topic (`OB-3`):
    <https://docs.aws.amazon.com/en_en/AmazonCloudWatch/latest/monitoring/Notify_Users_Alarm_Changes.html>.
  - re:Post's article on an alarm whose SNS notification never arrives: "The default AWS KMS key
    policy for Amazon SNS doesn't allow CloudWatch to perform kms:Decrypt and kms:GenerateDataKey API
    operations", so an alarm's topic is unencrypted or under a customer managed key that grants both
    (`OB-3`): <https://www.repost.aws/knowledge-center/cloudwatch-receive-sns-for-alarm-trigger>.
  - AWS Backup's `BackupSelection`: `Conditions` combine with AND, `ListOfTags` with OR and accepts
    only `StringEquals`, `NotResources` excludes (`OB-4`):
    <https://docs.aws.amazon.com/aws-backup/latest/devguide/API_BackupSelection.html>.
  - AWS Backup's *Assign resources with AWS CLI*: "those in "Resources" combined using a Boolean OR
    and those in "Conditions" combined with a Boolean AND", `NotResources` by OR; the page does not
    say how `ListOfTags` combines with the other fields, so `OB-4` reads it beside `Resources`:
    <https://docs.aws.amazon.com/aws-backup/latest/devguide/assigning-resources-json.html>.
  - AWS Organizations' backup policies, step 8.1's mechanism: the effective plan "appears in the AWS
    Backup console as an immutable plan" in each member account:
    <https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_backup.html>.
  - AWS Backup's cross-account page: "For backup plans that are managed by Organizations, the resource
    opt-in settings in the management account override the settings in a member account for that
    particular backup plan", which is why `OB-4` does not gate such a plan on Production's opt-in:
    <https://docs.aws.amazon.com/aws-backup/latest/devguide/manage-cross-account.html>.
  - A re:Post question that shows a policy-made plan in a member account, its id `orgs/<uuid>` and a
    selection by `ListOfTags` with empty `Resources`; the prefix `OB-4` reads is this page's, named by
    no AWS page found:
    <https://repost.aws/questions/QUoPwDLg6uTVGxqzYQ68L9YA/backup-plan-created-from-organizations-backup-policy-does-not-include-s3-buckets>.
  - re:Post's article on a backup policy that creates no jobs: a role or vault missing in the member
    account, the opt-in off in the management account, the policy attached at the wrong level:
    <https://repost.aws/knowledge-center/backup-policy-no-jobs-created>.
  - Route 53's `GetAccountLimit`: `MAX_HOSTED_ZONES_BY_OWNER`, the response's `Count` and
    `Limit.Value` (`OB-5`): <https://docs.aws.amazon.com/Route53/latest/APIReference/API_GetAccountLimit.html>.
  - The PrivateLink quotas: "Interface and Gateway Load Balancer endpoints per VPC", 50, `L-29B6F2EB`,
    one quota for both types; "Gateway VPC endpoints per Region", 20, `L-1B52E74A` (`OB-5`):
    <https://docs.amazonaws.cn/en_us/vpc/latest/privatelink/vpc-limits-endpoints.md>.
  - A re:Post question naming the Elastic IP quota "EC2-VPC Elastic IPs", `L-0263D0A3` (`OB-5`):
    <https://www.repost.aws/questions/QU0kIyNc3sSMGsk4VLYhlOiQ/cant-get-more-than-6-elastic-public-ip-addresses>.
  - AWS's blog on viewing SageMaker quota usage, which names no Studio app or job quota beyond a
    notebook instance's, so `OB-5` finds those by name and reads every name back:
    <https://aws.amazon.com/blogs/machine-learning/best-practices-for-viewing-and-querying-amazon-sagemaker-service-quota-usage>.

- The pages Stage 12's observability slices were written against, read 2026-10-18:
  - The same *Notifying users on alarm changes* page, whose confused-deputy example, `ArnLike` on
    `aws:SourceArn` with the account's alarms and `StringEquals` on `aws:SourceAccount`, is the shape of
    `CloudWatchAlarmsOfThisAccount` on both alerts topics:
    <https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Notify_Users_Alarm_Changes.html>.
  - `PutCompositeAlarm`: a rule names the alarms "that you have created", by name or ARN, up to 100
    children; the page says nothing of another account's alarms (step 2.2):
    <https://docs.aws.amazon.com/AmazonCloudWatch/latest/APIReference/API_PutCompositeAlarm.html>.
  - The dashboard body: a metric widget may carry one alarm annotation and no `metrics` array, an
    `alarm` widget takes 1-100 alarm ARNs, and a `log` widget's query starts with `SOURCE '<group>'`:
    <https://docs.aws.amazon.com/AmazonCloudWatch/latest/APIReference/CloudWatch-Dashboard-Body-Structure.html>.
  - Squid's `logformat` codes behind the proxy log's fields: `%<st` "Total size of reply sent to client
    (after adaptation)", `%>st` the request received from the client:
    <https://www.squid-cache.org/Doc/config/logformat/>.
  - IAM Access Analyzer pricing: unused access at 0.20 per IAM role or user analyzed a month, "charges
    occur once during setup, and then monthly on the first day of the month" (step 7.1):
    <https://aws.amazon.com/iam/access-analyzer/pricing/>.
  - Control Tower's AWS Backup integration, a landing-zone setting, and the resources it creates in a
    Central Backup account and a Backup Administrator account of the Security OU (step 8.1):
    <https://docs.aws.amazon.com/controltower/latest/userguide/backup.html> and
    <https://docs.aws.amazon.com/controltower/latest/userguide/backup-resources.html>.
  - The Price List offers for step 1's rows: `AmazonCloudWatch` for `us-west-2`, `sa-east-1` and the
    global `aws-other` region (dashboards), and `AWSCostExplorer`, through the region index:
    <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonCloudWatch/current/region_index.json> and
    <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/index.json>.

- Track alerts through Amazon SNS in AWS Control Tower (the topics the landing zone creates, and the fact that the Audit account e-mail is subscribed to `aws-controltower-AggregateSecurityNotifications` by default): <https://docs.aws.amazon.com/controltower/latest/userguide/sns.html>.

- Compliance notifications by SNS in the audit account (why those topics are too noisy to carry a break-glass alarm): <https://docs.aws.amazon.com/controltower/latest/controlreference/receive-notifications.html>.

- Amazon SNS SMS subscriptions (the second channel for the break-glass alarm, Stage 1a step 5): <https://docs.aws.amazon.com/sns/latest/dg/sns-mobile-phone-number-as-subscriber.html>.

- Amazon SNS SMS sandbox (a new account may only send to *verified* destination numbers — the one-time step before the break-glass SMS channel works): <https://docs.aws.amazon.com/sns/latest/dg/sns-sms-sandbox.html>, and the verification procedure: <https://docs.aws.amazon.com/sns/latest/dg/sns-sms-sandbox-verifying-phone-numbers.html>.

- Supported countries for SMS with AWS End User Messaging (the Brazil row: short codes yes, long codes no, sender IDs no, no registration required — so nothing has to be bought or filed for the break-glass SMS): <https://docs.aws.amazon.com/sms-voice/latest/userguide/phone-numbers-sms-by-country.html>.

- AWS End User Messaging SMS pricing (the only published source for the per-country SMS message price, which is not in the Price List bulk API — see `docs/PRICING.md` §6): <https://aws.amazon.com/end-user-messaging/pricing/>.

- Logging and monitoring in AWS Control Tower (what the landing zone logs and where): <https://docs.aws.amazon.com/controltower/latest/userguide/logging-and-monitoring.html>, and about logging: <https://docs.aws.amazon.com/controltower/latest/userguide/about-logging.html>.

- Resources not removed when a landing zone is decommissioned — names the CloudWatch log group `aws-controltower/CloudTrailLogs`, whose name in this landing zone carries a suffix (`SUP-503`), and its blueprint `AWSControlTowerBP-BASELINE-CLOUDTRAIL-MASTER`; from landing zone 3.0 it is created only in the management account, which is the log group the break-glass metric filter attaches to: <https://docs.aws.amazon.com/controltower/latest/userguide/resources-not-removed.html>.

- Control Tower's landing-zone API, its 2025 and 2026 release notes, the 4.0 migration guide and its key
  changes (read 2026-12-03, for `SUP-503`): none names the organization trail's bucket or log group or
  shows a suffix, and the 4.0 entry of 2025-11-17 announces separate S3 buckets for CloudTrail and Config
  without names: <https://docs.aws.amazon.com/controltower/latest/userguide/lz-api-launch.html>,
  <https://docs.aws.amazon.com/controltower/latest/userguide/2025-all.html>,
  <https://docs.aws.amazon.com/controltower/latest/userguide/2026-all.html>,
  <https://docs.aws.amazon.com/controltower/latest/userguide/landing-zone-v4-migration-guide.html>,
  <https://docs.aws.amazon.com/controltower/latest/userguide/key-changes-lz-v4.html>.

- CloudTrail AWS Management Console sign-in events — the Region a `ConsoleLogin` event records varies with the user type and the sign-in endpoint, and a root user's sign-in is recorded in one of `us-east-1`, `us-east-2` or `us-west-2`, with no rule given for which (read 2026-12-03); the break-glass alarm only sees them because the Control Tower trail is multi-region with global service events included (Stage 1a step 5): <https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-aws-console-sign-in-events.html>.

- CloudTrail concepts, global service events (read 2026-12-03, for Stage 1a step 5.1, through the
  fetch's summary of a truncated page): a trail created in the console includes global service events by
  default, and only the CLI, the SDKs or the API include or exclude them:
  <https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-concepts.html>.

- Sending CloudTrail events to CloudWatch Logs (the delivery leg the metric filter reads; read 2026-12-04: CloudTrail uses the log group as a delivery endpoint, describing no step through the trail's S3 bucket, and typically delivers within an average of about 5 minutes of the call, not guaranteed; the CloudWatch console's time column shows the delivery and `eventTime` the time CloudTrail logged the event, and the page does not say which of the two a log event's timestamp holds): <https://docs.aws.amazon.com/awscloudtrail/latest/userguide/send-cloudtrail-events-to-cloudwatch-logs.html>.

- Preparing an organization trail (why member-account events reach the management account's log group, which is what makes one metric filter cover every account): <https://docs.aws.amazon.com/awscloudtrail/latest/userguide/creating-an-organizational-trail-prepare.html>.

- CloudWatch Logs metric filters, and the JSON filter-pattern syntax used by the root-activity filter (read again 2026-12-03: a filter publishes data points only for events that happen after its creation, and the page does not say whether an event's timestamp or its arrival counts; read again 2026-12-04: nor which time a published data point carries): <https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/MonitoringLogData.html> and <https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/FilterAndPatternSyntax.html>.

- Centralize root access for member accounts — the prerequisites, the two capabilities, the console and CLI paths, and the statement that accounts created afterwards have no root credentials at all (Stage 1a step 6): <https://docs.aws.amazon.com/IAM/latest/UserGuide/id_root-enable-root-access.html>.

- Perform a privileged task on an AWS Organizations member account — the five task-policy ARNs, the console `Take privileged action` flow, and the two constraints that shape the step: root cannot call `sts:AssumeRoot`, and there is no global STS endpoint for it: <https://docs.aws.amazon.com/IAM/latest/UserGuide/id_root-user-privileged-task.html>.

- `AssumeRoot` API reference (session capped at 900 seconds, `TaskPolicyArn` required): <https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRoot.html>.

- Track privileged tasks in AWS CloudTrail — the two event shapes the break-glass alarm has to be read against: the `AssumeRoot` call itself (`sessionContext.assumedRoot = "true"`, `targetPrincipal`) and the in-session actions, which are logged in the target account as `userIdentity.type = "Root"` and therefore match the root-activity filter: <https://docs.aws.amazon.com/IAM/latest/UserGuide/cloudtrail-track-privileged-tasks.html>.

- AWS Control Tower strongly recommended preventive controls — the SCP artifacts for `AWS-GR_RESTRICT_ROOT_USER` and `AWS-GR_RESTRICT_ROOT_USER_ACCESS_KEYS`, neither enabled by default, and the `ExemptAssumeRoot` / `ExemptedPrincipalArns` parameters that keep the first one compatible with centralized root access (Stage 1c step 7): <https://docs.aws.amazon.com/controltower/latest/controlreference/strongly-recommended-preventive-controls.html>.

- AWS News Blog, centrally managing root access for customers using AWS Organizations (the launch post; the CLI sequence `enable-aws-service-access` → `enable-organizations-root-credentials-management` → `enable-organizations-root-sessions`): <https://aws.amazon.com/blogs/aws/centrally-managing-root-access-for-customers-using-aws-organizations/>.

- Resource control policies (RCPs) — the policy type has to be enabled at the organization root before an RCP can be attached, RCPs require an organization with *all features*, they do not affect resources in the management account, and service-linked roles are exempt while ordinary AWS service principals are not (Stage 1c step 7.8): <https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_rcps.html>.

- RCP examples, and the AWS caution that a deny-based RCP "can unintentionally limit or block your use of AWS services unless you add the necessary exceptions" — the source of the `aws:PrincipalIsAWSService` carve-out beside `aws:PrincipalOrgID`: <https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_rcps_examples.html> and <https://github.com/aws-samples/resource-control-policy-examples>.

- Enabling an organization policy type (`RESOURCE_CONTROL_POLICY`, `TAG_POLICY`, `DECLARATIVE_POLICY_EC2` — none of them on by default, unlike the SCPs Control Tower enables): <https://docs.aws.amazon.com/organizations/latest/userguide/enable-policy-type.html>.

- Delegated administrator for AWS Organizations — policy management delegated to a member account through a resource-based delegation policy, a different mechanism from `register-delegated-administrator` and the precondition Stage 2 step 5.1 (INT-20) creates before Terraform can own the SCPs: <https://docs.aws.amazon.com/organizations/latest/userguide/orgs_delegate_policies.html>.

- Resource-based policy examples for AWS Organizations — the action lists, the `organizations:PolicyType` condition, the root/OU/account resource ARNs, the caution that the delegation reaches *"policies created by any account in the organization, including the management account"*, and the sentence that decides the wildcard form for a two-level OU tree: naming a single OU *"excludes child OUs and accounts under child OUs"* (Stage 2 step 5.1): <https://docs.aws.amazon.com/organizations/latest/userguide/security_iam_resource-based-policy-examples.html>.

- Create a resource-based delegation policy — the console path used in Stage 2 step 5.1 (**Settings** → **Delegated administrator for AWS Organizations** → **Delegate** → JSON editor → **Create policy**), the `PutResourcePolicy` + `DescribeResourcePolicy` minimum, and the reminder that the delegated account's principals still need the matching identity-based permissions. Two constraints stated here and nowhere else: `NotAction` and `NotResource` are rejected in delegation policies since 2026-06-30 as *"incompatible with the delegation allowlist model"*, so `policies/`'s exemption idiom is unavailable in this one document; and the delegable actions are a published closed list, to check before widening the grant: <https://docs.aws.amazon.com/organizations/latest/userguide/orgs-policy-delegate.html>.

- `aws_organizations_resource_policy` — the Terraform resource for the delegation document (`content`, `tags`; import id `rp-…`). Leaving the delegation out of Terraform is a decision, not a provider gap (Lesson 8): `docs/GENERAL_PLAN.md`'s principle 1 plus the circularity of a slice owning its own authorization, recorded in [`POLICIES.md`](../terraform-live/identity/org-policies/POLICIES.md): <https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/organizations_resource_policy>.

- Configuring S3 Object Lock — enabling it on an *existing* bucket from the console or `put-object-lock-configuration`, the permanence ("you can't disable Object Lock or suspend versioning for that bucket"), and the constraint that decides which Control Tower bucket this applies to: a bucket with Object Lock cannot be a destination for S3 server access logs (Stage 1d step 9): <https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock-configure.html>.

- Managing GuardDuty accounts with AWS Organizations — "For this administrator account, GuardDuty gets enabled automatically only in the current AWS Region", which is why the delegation travels with the enablement (Stage 15): <https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_organizations.html>.

- Setting GuardDuty organization auto-enable preferences — `ALL` covers "all the accounts in an organization", including "those accounts that may have been suspended or removed" and "the delegated GuardDuty administrator account", with up to 24 h to propagate (Stage 15 step 2). Management's own coverage is answered by the members page below (Stage 15 verification (i)): <https://docs.aws.amazon.com/guardduty/latest/ug/set-guardduty-auto-enable-preferences.html>.

- Designating a delegated GuardDuty administrator account — the one-line CLI form
  (`enable-organization-admin-account --admin-account-id … --region us-west-2`), and the two
  properties that shape Stage 15 step 1: the designation is per-Region, and the *same* account must be
  the administrator in every Region where GuardDuty is enabled:
  <https://docs.aws.amazon.com/guardduty/latest/ug/delegated-admin-designate.html>.

- Permissions required to designate a delegated GuardDuty administrator account — the management
  account needs `guardduty:EnableOrganizationAdminAccount` plus the Organizations reads, and
  `iam:CreateServiceLinkedRole` on `AWSServiceRoleForAmazonGuardDuty` only to designate itself. Read
  for Stage 15 step 5 with the two rows below: `POLICIES.md`'s "carve out a named administration role"
  alternative has no candidate among GuardDuty's own creations:
  <https://docs.aws.amazon.com/guardduty/latest/ug/organizations_permissions.html>.

- Service-linked role permissions for Malware Protection for EC2 — a second GuardDuty role,
  `AWSServiceRoleForAmazonGuardDutyMalwareProtection`, trusted by
  `malware-protection.guardduty.amazonaws.com`, created when the plan is first enabled, which it is by
  default for an account new to GuardDuty, and not deleted when the plan is disabled. Read 2026-10-20
  for Stage 15 step 5 and decision 1 (c):
  <https://docs.aws.amazon.com/guardduty/latest/ug/slr-permissions-malware-protection.html>.

- The two roles' managed policies, `AmazonGuardDutyServiceRolePolicy` v13 and
  `AmazonGuardDutyMalwareProtectionServiceRolePolicy` v2: neither holds a `guardduty:` action, and the
  first allows `iam:CreateServiceLinkedRole` for `malware-protection.guardduty.amazonaws.com`. Read
  2026-10-20 for Stage 15 step 5:
  <https://docs.aws.amazon.com/aws-managed-policy/latest/reference/AmazonGuardDutyServiceRolePolicy.html>
  and <https://docs.aws.amazon.com/aws-managed-policy/latest/reference/AmazonGuardDutyMalwareProtectionServiceRolePolicy.html>.

- Adding members to the GuardDuty organization — "There is an exception to the organization
  management account. Before the management account gets added as a GuardDuty member, it must have
  GuardDuty enabled." This answers the first half of Stage 15 verification (i) by documentation:
  auto-enable `ALL` does not reach Management on its own, so coverage there is a deliberate act (its
  step 2a, decision 3): <https://docs.aws.amazon.com/guardduty/latest/ug/add-member-accounts-guardduty-organization.html>.

- Monitoring GuardDuty usage and estimating costs — the 30-day free trial is per account and covers
  every protection plan, and usage is published hourly to CloudWatch under `AWS/GuardDuty`
  (`AnalyzedCount`/`AnalyzedBytes` per data source). Read for Stage 15's Cost section: the trial
  prices S3 Protection without paying for it, and at Stage 15 the estate is populated, so the window
  measures something (Lesson 7): <https://docs.aws.amazon.com/guardduty/latest/ug/monitoring_costs.html>.

- Amazon GuardDuty FAQs — "GuardDuty Runtime Monitoring is the only protection plan that is not
  enabled by default when you turn on GuardDuty for the first time", with the same "turned on by
  default" answer given for S3 Protection, EKS Protection and Malware Protection. So the paid add-ons
  arrive on and must be switched off (Stage 15 step 3), and the switch is denied to Audit by
  `DenyGuardDutyTampering` (Stage 15 step 0, decision 1): <https://aws.amazon.com/guardduty/faqs/>.

- Pricing in GuardDuty — the table of the plans enabled by default, re-read 2026-10-20 for Stage 15
  step 0: EKS, S3, RDS and Lambda Protection and the GuardDuty-initiated scan of Malware Protection for
  EC2 on; Runtime Monitoring, the on-demand scan and Malware Protection for S3 and for AWS Backup off; AI
  Protection absent: <https://docs.aws.amazon.com/guardduty/latest/ug/guardduty-pricing.html>. AI
  Protection's pages enable it as an act, feature `AI_PROTECTION`, and state no default:
  <https://docs.aws.amazon.com/guardduty/latest/ug/ai-protection.html> and
  <https://docs.aws.amazon.com/guardduty/latest/ug/ai-protection-enable-multiple-accounts.html>.

- GuardDuty Investigation (Preview), read 2026-10-20 for Stage 15 step 0 and verification ii: the
  `AI_ANALYST` detector feature enabled as an act, through `UpdateDetector` or the console's
  **Settings**, with no default stated; investigations created by the administrator alone, on Amazon
  Bedrock models through cross-Region inference, `us-east-1`, `us-east-2` or `us-west-2` serving a
  request from Oregon: <https://docs.aws.amazon.com/guardduty/latest/ug/guardduty-investigation.html>.

- GuardDuty policies in AWS Organizations, the `GUARDDUTY_POLICY` type, read 2026-10-20 for Stage 15
  decision 4. The overview: per-Region enablement of the foundational detector and seven plans, scoped by
  the attachment, the Regional auto-enable settings suspended once the type is enabled:
  <https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_guardduty.html>. The
  syntax: a `default` block or one per Region, each feature `enabled` or `disabled`, a Region block
  replacing the default rather than merging with it, and no key for the `AI_ANALYST` detector feature
  (Stage 15 step 3):
  <https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_guardduty_syntax.html>.
  Getting started, which admits as author the management account or an Organizations delegated
  administrator for the type, and lists Management's `AWSServiceRoleForAmazonGuardDuty` among its checks:
  <https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_guardduty_getting_started.html>.

- GuardDuty's side of the same policies, read 2026-10-20 for Stage 15 decision 4. The prerequisites, the
  delegated administrator and the delegation policy among them:
  <https://docs.aws.amazon.com/guardduty/latest/ug/guardduty-organization-policies.html>. A managed plan
  read-only through the console and API, and policies authored by the delegated administrator alone:
  <https://docs.aws.amazon.com/guardduty/latest/ug/guardduty-organization-policies-how-it-works.html>.
  Management covered only once its service-linked role exists, a disabled plan turned off where it is on,
  changes applied asynchronously, a detach that leaves GuardDuty on, and disabling the type restoring
  auto-enable: <https://docs.aws.amazon.com/guardduty/latest/ug/guardduty-organization-policies-considerations.html>.
  A covered account that is not yet a member added as one, and `DescribeEffectivePolicy` callable from
  any account: <https://docs.aws.amazon.com/guardduty/latest/ug/guardduty-organization-policies-review-impact.html>.
  The console flow in the delegated administrator, a plan left unselected left unmanaged:
  <https://docs.aws.amazon.com/guardduty/latest/ug/guardduty-organization-policies-create-console.html>.

- `aws_organizations_policy`'s `type` validator, read 2026-10-20 for Stage 15 decision 4. The resource
  validates against the Go SDK's `PolicyType` enum:
  <https://github.com/hashicorp/terraform-provider-aws/blob/main/internal/service/organizations/policy.go>.
  The enum gains `GUARDDUTY_POLICY` in `service/organizations` v1.61.0 (2026-09-30):
  <https://github.com/aws/aws-sdk-go-v2/blob/main/service/organizations/CHANGELOG.md>. Provider 6.68.0
  is the first to require that version, 6.67.0 requiring v1.60.0:
  <https://github.com/hashicorp/terraform-provider-aws/blob/v6.68.0/go.mod>. The resource's
  documentation lists twelve values without it:
  <https://github.com/hashicorp/terraform-provider-aws/blob/main/website/docs/r/organizations_policy.html.markdown>.

- How EC2 instance stop and start works — Elastic IP addresses belong to the network interface, which is listed under "resources that persist" across a stop/start (and the address bills while the instance is stopped). Answers Stage 4 verification (ii) by documentation: "re-associate on start" is unnecessary code: <https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/how-ec2-instance-stop-start-works.html>.

- Compatibility for changing the instance type — *"AMIs are specific to the architecture of the
  processor, so you must select an instance type with the same processor architecture as the current
  instance type"*; an incompatible choice is not a resize at all, it means launching a new instance
  and migrating. Read 2026-08-20 when the VPN host's size became a slice parameter (`vpn.md` §S6):
  every value that parameter admits sits in one family, the one the module's pinned AL2023 AMI
  matches. The same sentence makes the user's move of the host to amd64 a replacement: the module's
  AMI changes (`-arm64` → `-x86_64`, `wireguard-v0.3.0`), the instance is destroyed and recreated, the
  user data re-runs, and the admitted values become `t3.*` where they were `t4g.*`:
  <https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/resize-limitations.html>.

- Change the instance type for your Amazon EC2 instance — *"You must stop your instance before you
  can change its instance type"*, and the public-IPv4 warning that follows is scoped to addresses that
  are not Elastic. Switching the VPN host's size is therefore a stop/start the Terraform provider
  performs in one apply, in either direction, with the `[P]` Elastic IP and every client `.conf`
  untouched: <https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/change-instance-type-of-ebs-backed-instance.html>.

- Modify an Amazon EBS volume using Elastic Volumes operations — its limitations: *"You can't decrease
  the volume size."* The page's route to a smaller volume is a new one and an application-level copy
  (`rsync`); GitLab's goes through its backup and restore instead, since the Terraform provider plans a
  decrease as an in-place update (Stage 12 step 5.3, read 2026-11-09):
  <https://docs.aws.amazon.com/ebs/latest/userguide/ebs-modify-volume.html>.

- Extend the file system after resizing an Amazon EBS volume — a larger volume needs its partition, when
  it has one, then its filesystem extended on the instance, `xfs_growfs -d <mount point>` for XFS
  (`runbooks/gitlab.md` §B, read 2026-11-09):
  <https://docs.aws.amazon.com/ebs/latest/userguide/recognize-expanded-volume-linux.html>.

- AWS: Denies access to AWS based on the source IP — the deny-by-IP example, with the note that "the policy does not deny requests made by AWS services using forward access sessions, as the original requester's IP address is preserved". That scopes Stage 4 step 8.1's `aws:ViaAWSService` carve-out: FAS flows survive the bare `NotIpAddress`, and the carve-out defends the on-behalf calls that are *not* FAS: <https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_examples_aws_deny-ip.html>.

- Quotas and limits in IAM Identity Center — a permission set's inline policy holds at most 32,768 bytes and 10,240 non-whitespace bytes, not increasable — the ceiling Stage 4 verification (vii) watches, because the overflow fails at provisioning rather than in `plan`: <https://docs.aws.amazon.com/singlesignon/latest/userguide/limits.html>.

- The AL2023 core repository index for `us-west-2`, read through the repo bucket itself — the
  measurement (2026-08-16) that `wireguard-tools`, `amazon-cloudwatch-agent` and `iptables-nft` all
  exist in the repository the 9.3 allow-list admits, so Stage 4's user data installs everything
  through the S3 gateway endpoint (Stage 4 steps 1.2 and 7.2; the repo's `primary.xml.gz` was grepped
  from the mirror the bucket names). The URL carries the `/x86_64/` mirror path — the architecture the
  host moved to on 2026-08-20, so the amd64 host inherits the measurement:
  <https://al2023-repos-us-west-2-de612dc2.s3.dualstack.us-west-2.amazonaws.com/core/mirrors/latest/x86_64/mirror.list>.

- Integrating Security Hub CSPM with AWS Organizations — designating the delegated administrator "enables Security Hub CSPM in the current AWS Region for the delegated administrator account", the same coupling as GuardDuty (Stage 1b step 8.1): <https://docs.aws.amazon.com/securityhub/latest/userguide/designate-orgs-admin-account.html>.

- Introduction to AWS Security Hub CSPM (read 2026-08-20, before Stage 5a step 13 ran) — the product that "runs checks against security controls" for FSBP/CIS/PCI/NIST is Security Hub CSPM, distinct from the newer Security Hub beside it in the console and in the CLI (`describe-hub` vs `describe-security-hub-v2`). Also the 30-day, per-account free trial on first enablement, which is why step 13 puts nothing on the bill for a month: <https://docs.aws.amazon.com/securityhub/latest/userguide/what-is-securityhub.html>.

- Understanding central configuration in Security Hub CSPM — Stage 5a step 13's mechanism. Local configuration (the default) auto-enables only "in *new* organization accounts in the current Region" and "doesn't apply to existing organization accounts", so "auto-enable for existing and future accounts" is not a setting anyone can choose (verification (ix), answered NO by documentation; Lesson 36). Central configuration does it: configuration policies associated with the root, covering existing accounts, future accounts and every OU; the *recommended* policy is FSBP-and-nothing-else with "all existing and new FSBP controls" enabled. A centrally managed account cannot run `BatchUpdateStandardsControlAssociations`, so disabling a control means editing the policy, not clicking in the account (step 13.3): <https://docs.aws.amazon.com/securityhub/latest/userguide/central-configuration-intro.html>.

- Enabling central configuration in Security Hub CSPM — the prerequisites and both paths. The home Region doubles as the finding-aggregation Region; the console workflow says "Select at least one Region to link to the home Region", which on this organization would push a configuration policy into a Region the `us-west-2` ceiling denies, while the CLI path (`update-organization-configuration --no-auto-enable --organization-configuration ConfigurationType=CENTRAL`, run from the delegated administrator) takes no linked-Region argument at all — why step 13.1a prefers CloudShell in Audit over the console. The aggregator's `NO_REGIONS` mode, "aggregates no data because no Regions are selected", is the single-Region case: <https://docs.aws.amazon.com/securityhub/latest/userguide/start-central-configuration.html>.

- Disabling Security Hub CSPM (read 2026-10-09, before the FSBP pause) — a configuration policy can disable the service for members, but *"Security Hub CSPM doesn't apply the policy to the delegated administrator account"*; a disabled account's archived findings go after 30 days and its active findings, insights and settings after 90: <https://docs.aws.amazon.com/securityhub/latest/userguide/securityhub-disable.html>.

- Disabling a security standard (read 2026-10-09) — checks stop, findings are archived in 3-5 days, the `securityhub-*` Config rules are deleted with a 12-hour retry that cannot run once no standard is left; under central configuration the standard is removed from the policy: <https://docs.aws.amazon.com/securityhub/latest/userguide/disable-standards.html>.

- Updating configuration policies (read 2026-10-09) — associated accounts *"automatically start using the updated policy"*, every list field is a full replacement, `PENDING` may take 24 h: <https://docs.aws.amazon.com/securityhub/latest/userguide/update-policy.html>.

- Creating and associating configuration policies (read 2026-10-09) — the `ServiceEnabled`, `EnabledStandardIdentifiers` and `SecurityControlsConfiguration` fields, one target per CLI call: <https://docs.aws.amazon.com/securityhub/latest/userguide/create-associate-policy.html>.

- `SecurityHubPolicy` API reference (read 2026-10-09) — every field `Required: No`; an empty `EnabledStandardIdentifiers` beside `ServiceEnabled: true` was accepted, measured the same day: <https://docs.aws.amazon.com/securityhub/1.0/APIReference/API_SecurityHubPolicy.html>.

- Enabling and configuring AWS Config for Security Hub CSPM — two things Stage 5a step 13.0 turns on. A control whose resource type is not recorded returns a `WARNING` finding that "doesn't actually evaluate the configuration state of the resource" (Lesson 13's shape as a service behaviour). With both Security Hub CSPM and Security Hub enabled, CSPM creates a service-linked recorder `AWSConfigurationRecorderForSecurityHubCSPM` and "Security Hub does not use the customer-managed configuration recorder in AWS Config" — here Control Tower's `aws-controltower-BaselineConfigRecorder` — which is why step 13.0 refuses the v2 product. Recording `AWS::Config::ResourceCompliance` is not required for the checks to work, a Stage 12 cost lever: <https://docs.aws.amazon.com/securityhub/latest/userguide/securityhub-setup-prereqs.html>.

- Monitor resource changes with AWS Config (Control Tower) — landing zone 3.0+ limits *global* resources to the home Region, and the only documented way to customise which resource types are recorded is the lifecycle-event solution, not a Control Tower setting (Stage 1d step 10): <https://docs.aws.amazon.com/controltower/latest/userguide/monitoring-with-config.html> and <https://aws.amazon.com/blogs/mt/customize-aws-config-resource-tracking-in-aws-control-tower-environment/>.

- `iam-root-access-key-check` (AWS Config managed rule) — identifier `IAM_ROOT_ACCESS_KEY_CHECK`, trigger type Periodic, no parameters: it evaluates on a schedule against the account rather than on a recorded configuration item, so it is independent of whatever Stage 1d step 10.3 decides about the recorder's scope (Stage 1d step 10.4): <https://docs.aws.amazon.com/config/latest/developerguide/iam-root-access-key-check.html>.

- Managing AWS Config rules across an organization — why 10.4 creates the rule by hand in Management instead of deploying it as an organization Config rule from the Audit delegated administrator: AWS Config does not create the service-linked role in the management account by itself, and "if you do not have an SLR for your management account, you will not be able to deploy resources to that account from a delegated administrator account"; member accounts are unaffected (Stage 1d step 10.4): <https://docs.aws.amazon.com/config/latest/developerguide/config-rule-multi-account-deployment.html>.

- Region deny control applied to the OU (`CT.MULTISERVICE.PV.1`) — the *configurable*, OU-scoped Region deny, with its `AllowedRegions` / `ExemptedActions` / `ExemptedPrincipalARNs` parameters and the full default `NotAction` and principal-exemption lists in its SCP artifact; the control that can be exercised against the `Policy Test` OU first (Stage 1c step 7.7): <https://docs.aws.amazon.com/controltower/latest/userguide/ou-region-deny.html>.

- Configure the Region deny control (`GRREGIONDENY`) — the landing-zone-wide variant: enabled from *Landing zone settings → Modify settings*, applies to every registered OU at once, cannot deny the home Region, and requires that no resources already exist in the denied Regions (Stage 1c step 7.7): <https://docs.aws.amazon.com/controltower/latest/userguide/region-deny.html>.

- Strongly recommended preventive controls (Control Tower) — the status of `AWS-GR_RESTRICT_ROOT_USER` and `AWS-GR_RESTRICT_ROOT_USER_ACCESS_KEYS`, and the `ExemptAssumeRoot` parameter that carves the centralized-root `sts:AssumeRoot` path back out — set per OU, only on `AWS-GR_RESTRICT_ROOT_USER`, and it does not accept `false` (Stage 1c step 7.7): <https://docs.aws.amazon.com/controltower/latest/controlreference/strongly-recommended-preventive-controls.html>.

- IAM Identity Center information in CloudTrail — the three event sources that record a group-membership change: `sso-directory.amazonaws.com` (`AddMemberToGroup`/`RemoveMemberFromGroup`, console), `identitystore.amazonaws.com` (`CreateGroupMembership`/`DeleteGroupMembership`, API/Terraform) and `sso.amazonaws.com` (`CreateAccountAssignment`/`DeleteAccountAssignment`), with AWS's own recommendation to "consider both public and console API operations" (Stage 1b step 8.3): <https://docs.aws.amazon.com/singlesignon/latest/userguide/sso-info-in-cloudtrail.html>.

- Modifications to CloudTrail event data of IAM Identity Center — the January 2025 changes to `userName`, `principalId`, `userIdentity` type and group `displayName`. The Stage 1b step 8.3 filter matches every membership and assignment event and keys on nothing, because a pattern keyed on identity-plane payload fields, name or GUID, has a hidden expiry (`docs/plan/institutional-delta.md` carries the row for when filtering becomes necessary again): <https://aws.amazon.com/blogs/security/modifications-to-aws-cloudtrail-event-data-of-iam-identity-center/>.

- AWS Organizations increases SCP quotas (May 2026) — 10 SCPs per node and 10 240 characters per policy, up from 5 and 5 120; RCP quotas are not part of the same increase — the sizing budget Stage 1c step 7.1 states: <https://aws.amazon.com/about-aws/whats-new/2026/05/aws-organizations-increased-scp-quotas/>.

- Establish permissions guardrails using data perimeters — the trusted-resources SCP shape Stage 1c step 7.5 uses for `aws:ResourceOrgID`: `StringNotEqualsIfExists` beside `BoolIfExists` on `aws:PrincipalIsAWSService`, so a call that does not populate the key is not denied and calls AWS makes on your behalf are not caught: <https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_data-perimeters.html> and <https://aws.amazon.com/blogs/security/establishing-a-data-perimeter-on-aws-allow-only-trusted-resources-from-my-organization/>.

- Notebooks in SageMaker Unified Studio — three facts for the 2026-08-13 objectives: notebooks run on JupyterLab spaces; the default Spark runtime is Amazon Athena for Apache Spark, which "doesn't support Virtual Private Cloud (VPC)", with EMR Serverless / EMR / Glue as the VPC-capable alternatives and a *Network isolation* procedure for disabling it; and notebooks do not support trusted identity propagation — in an Identity Center domain they use *compatibility permission mode* for data access (Stage 1c step 7.6's action table; `docs/plan/open-questions.md` items 12 and 13): <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/notebooks.html>.

- Spaces in SageMaker Studio / Unified Studio — a space is "a combination of a compute instance, storage and other runtime configurations" behind a JupyterLab or Code Editor application, created through `sagemaker:CreateSpace` / `sagemaker:CreateApp`. The evidence that settled decision 1 of Stage 1c: denying the *classic* `sagemaker:CreateNotebookInstance` costs none of the `CLAUDE.md` notebook objectives, because they are a different product surface: <https://docs.aws.amazon.com/sagemaker/latest/dg/studio-updated-jl-user-guide-create-space.html> and <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/jupyterlab.html>.

- Stage 6's documentation pass (read 2026-08-16) — the pages behind
  [`stage-06a-unified-studio.md`](plan/stages/stage-06a-unified-studio.md):
  - *Network isolation in SMUS* — the required VPC-endpoint table (`datazone` included), the
    three-control Athena Spark disable (the SCP on `athena:StartSession`/`UpdateSession` being the only
    one that spares Athena SQL), and the network-conditioned deny for the domain execution role
    (`DenyUserAccessFromUnauthorizedVPCs`):
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/network-isolation.html>.
    Re-read 2026-08-19: AWS ships the deny statement verbatim (`Sid` `DenyAthenaSparkStartSession`,
    `Resource` `arn:aws:athena:*:*:workgroup/*`); the Tooling Athena flag applies to new projects only;
    the third control is *"remove Amazon Athena Spark permissions from individual project IAM
    policies"*, a grant-shaped edit on blueprint-authored policies rather than the permissions boundary
    Stage 6 step 2.1 builds; and `DenyUserAccessFromUnauthorizedVPCs` carries three conditions, the
    third `StringLike aws:userid = *:user-*`, which confines it to portal users and spares the catalog
    service on the same role. The endpoint tables are split *required* (`athena`, `datazone`(+`-fips`),
    `ec2`, `ec2messages`, `q`, `s3`, `sagemaker.api`, `sagemaker.runtime`, `glue`, `kms`,
    `secretsmanager`, `sts`, `ssm`, `ssmmessages`) and *optional* (per blueprint); the `q` row pairs
    with `com.amazonaws.us-east-1.codewhisperer`, *"available only in us-east-1"*, which a `us-west-2`
    VPC cannot reach through an interface endpoint (Stage 6 step 4.2). Re-read 2026-08-24, attributing
    the on-VPN portal break: a third table, *Public internet access*, states that the portal's client
    assets, its client APIs (`agent.datazone.<region>.api.aws` among them) and the IdC sign-in endpoints
    *require the public internet* — so one page instructs the `datazone` endpoint and requires a name
    that endpoint's private zone shadows (authoritative for the subtree; `NETWORK.md` §5). The required
    tables are scoped by the page's own no-internet premise, never by `VpcOnly`: its troubleshooting
    table answers *"Private with NAT + Private with NAT: Works as expected, no action needed"* (Lesson
    41); where the two tables collide, the browser-facing one wins. Re-read 2026-08-25 against the live
    page: a *VPC troubleshooting* section carries the scenario table behind the "your domain may be
    using a public subnet" banner, with *Private with NAT* blessed twice and *"network calls … route
    over the public internet when that network path is available"* stated outright; the public-internet
    section's four tables (portal assets, portal client APIs, IdC sign-in, console web client) seed the
    Sandbox allow-list's portal/console block (`EXC-06`'s exit path). Required-table diff against this
    estate: the non-fips gaps are exactly `ec2`, `ec2messages`, `q`/`codewhisperer`, `secretsmanager`,
    `ssm`, `ssmmessages`, all NAT-served under design A and added only by measurement (verification
    (viii)). Re-read 2026-09-05 for the 6b-6d review, the optional table in full, because under design
    B a project whose blueprint's endpoints are missing has no path at all rather than a slower one; its
    scoping sentence is *"Create these Amazon VPC endpoints if you plan to deploy Amazon SageMaker
    Unified Studio projects that include blueprints using the services listed below"*: Amazon Bedrock
    (`bedrock-agent`, `bedrock-agent-runtime`, `bedrock-runtime`); Athena Spark (`athena.sessions`,
    `athena.dashboard`, `athena.persistent-dashboard`); Glue interactive sessions (`glue.sessions`);
    CloudWatch (`logs`); EMR (`elasticmapreduce`, `elasticmapreduce-services`, `emr-serverless`,
    `emr-serverless-services.livy`, `emr-serverless-services.sessions`, `emr-serverless.dashboard`,
    `emr-dashboard`, `elasticmapreduce-fips`); EMR on EKS (`emr-containers`); RDS; Redshift (six
    names); Portal Query Editors (`sqlworkbench`, `sqlworkbench-v2`); CodeCommit; and CodeConnections
    (`codeconnections.api`, `codestar-connections.api`), which open question 26's `gitConnectionArn`
    would need — Stage 7's input rather than Stage 6's. The same reading confirmed the `q` row still
    pairs with the `us-east-1`-only `codewhisperer`, and that *"If Amazon VPC endpoints are missing or
    misconfigured, network calls … route over the public internet when that network path is
    available"* stops being true under design B, which is why 6c step 5.3 turns the optional table into
    a costed decision.
  - *Manage Tooling blueprint parameters* — `sagemakerDomainNetworkType` (default `VpcOnly`),
    `lifecycleManagement` / `idleTimeoutInMinutes` / `maxIdleTimeoutInMinutes`, `maxEbsVolumeSize`, and
    the per-parameter *Editable* flag that turns a default into a control (Stage 6 steps 1.5, 8.1):
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/manage-tooling-blueprint.html>.
  - *Supported blueprints* — the real names (Tooling, LakeHouseDatabase/`DataLake`, LakehouseCatalog,
    RedshiftServerless, EMRServerless, EMRonEC2, Workflows, MLExperiments, PartnerApps, Quicksight,
    AmazonBedrockGenerativeAI); there is no "ML experience" blueprint:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/supported-blueprints.html>.
    Re-read 2026-08-19 for the per-blueprint *Resources created* column: `LakehouseCatalog`
    *"provisions a new catalog in the Amazon SageMaker Lakehouse that is backed by Amazon Redshift
    Managed Storage"*; the Glue/Athena form is `LakeHouseDatabase`/`DataLake` (Glue databases, Lake
    Formation permissions, Athena workgroups) — Stage 6 decision 4. `Workflows` *provides the
    CloudFormation template* for the MWAA environment, and the page does not say when the environment is
    created (re-read 2026-12-04; `SUP-163` holds the inference); `MLExperiments` is an OnDemand MLflow
    tracking server; the combined
    `AmazonBedrockGenerativeAI` blueprint carries seven `AmazonBedrock*` sub-blueprints. Measured
    against the live domain 2026-08-21: `datazone list-environment-blueprints --managed` returns 23
    where the console lists 13, and they reconcile exactly — `AmazonBedrockGenerativeAI` is a console
    grouping with no API identifier, expanding into the seven; `LakeHouseDatabase` is the API's
    `DataLake`; four are API-only, never offered by the console (`LakehouseAdmin`, `S3Bucket`,
    `S3TableCatalog`, `ToolingLite`); and three of the page's names do not resolve —
    `EMRServerless`→`EmrServerless`, `EMRonEC2`→`EmrOnEc2`, `Quicksight`→`QuickSight`. `US-3`
    enumerates the names rather than matching a prefix, which would silently admit anything AWS adds
    under the namespace (Lesson 38).
  - *Associated accounts* — the association is a console flow in which DataZone creates the RAM share
    on the domain's behalf (no public API), and the member account configures blueprints, the
    provisioning and manage-access roles and the VPC parameters (Stage 6 steps 1.3-1.4, INT-12):
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/associated-accounts.html>
    and <https://docs.aws.amazon.com/datazone/latest/userguide/working-with-associated-accounts.html>.
    Both pages re-read 2026-08-21, before 1.3 ran: the surface is
    `https://console.aws.amazon.com/datazone` on both sides — *View domains → the domain → Account
    associations tab → Request association* in the domain account, *View requests → Review request →
    Accept and configure AWS association → Accept new permissions* in the member — not the
    `dzd-*.sagemaker.<region>.on.aws` portal. The V1 page carries a *RAM Policy* selector
    (`AWSRAMPermissionDataZonePortalReadWrite`, DataZone APIs plus data portal access, against
    `AWSRAMPermissionDataZoneDefault`, APIs only) and a 7-day invitation expiry; the V2 page states
    neither. Both accept flows offer to build the environment inline — V2's *Next steps for your
    domain* Configure buttons, V1's *DefaultDataLake/DefaultDataWarehouse* checkboxes with their *"have
    Amazon DataZone create and use a new IAM role"* pickers — a console route that mints roles this
    repository owns by name and skips `environment_role_permission_boundary` (INT-15; Lesson 17).
    Measured 2026-08-21 by running the flow: there is no invitation and no expiry — with Stage 1d's
    org-wide RAM enablement the console creates the share organization-scoped and it auto-accepts,
    zero invitations in either member account, so the accept flows are never reached; and the RAM
    Policy selector does not exist in this console, which offers *AWS Organization-only RAM share* and
    *IAM users can access APIs only* instead, producing
    `AWSRAMPermissionsAmazonDatazoneDomainExtendedServiceAccess`, a name RAM publishes and the
    documentation does not. `ram list-permissions --resource-type datazone:Domain` returns six, and
    neither `AWSRAMPermissionDataZoneDefault` nor `AWSRAMPermissionDataZonePortalReadWrite` is among
    them. The APIs-only choice is the design's no-portal decision under a different name.
  - *Trusted identity propagation in SMUS* — supported since 2025-09 for Athena/Redshift/Glue/EMR
    through the Tooling parameter `enableTrustedIdentityPropagationPermissions`; JupyterLab and Visual
    ETL still resolve through the project role (open question 13, Stage 6 decision 2):
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/trusted-identity-propagation.html>
    and <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/using-project-tip.html>.
  - *Remote access to spaces* — the SMUS policy scoping `sagemaker:StartSession` by the
    `AmazonDataZoneProject`/`AmazonDataZoneUser` tags, the `sagemaker:RemoteAccess` condition key, the
    IAM-credential/12-hour residual, and the incompatibility with TIP (Stage 6 step 3.2):
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/configuring-sagemaker-unified-studio-remote-access.html>
    and <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/network-config-remote-access.html>.
  - *BYOI in SMUS* — a custom image attaches to the Tooling-provisioned SageMaker AI domain in the
    member account; the Dockerfile specification; the ECR same-Region requirement (Stage 6 steps
    5.0-5.1, INT-01/INT-17):
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/byoi-how-to.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/byoi-specifications.html>
    and <https://docs.aws.amazon.com/sagemaker/latest/dg/studio-updated-byoi-how-to-attach-to-domain.html>.
    Re-read 2026-08-21 to write the build code (`images/`): `jupyterlab/default` is the health-check
    *Base URL* (`jupyterlab/default/api/status`, port 8888, one application always named `default`);
    the required base image is `public.ecr.aws/sagemaker/sagemaker-distribution`, version ≥ `2.6-cpu`,
    because those images carry the extensions without which an image will not run in SMUS. Three
    constraints the `Dockerfile`s enforce: no `ENTRYPOINT` — adding one *"will not work as expected"*,
    the distribution's `_entrypoint.sh` must survive, and a custom one is a `ContainerConfig` setting;
    `/opt/ml`, `/opt/.sagemakerinternal` and `/var/log/studio` are AWS's; and the space's EBS volume
    mounts at `/home/sagemaker-user`, a path that cannot be changed, so anything a user must write goes
    there and everything baked goes read-only under `/opt`. `UID=1000`/`GID=100` are *supported
    values* and the ids are remapped at runtime — the live `4.4.1-cpu` image runs `sagemaker-user` at
    57439, so the AWS sample's `NB_UID`/`NB_GID` are a convention rather than a requirement. Measured
    against the public registry the same day (anonymous Docker Registry v2 API — no IAM action, so
    `DenyEcrPublicEntirely` does not reach it): `4.4.1-cpu` is
    `sha256:9c1ea89f6ae62261de895f51fceb9f084c526829d50e21bcead175e3cfcfeb40`, `linux/amd64`, Ubuntu
    24.04, micromamba at `/opt/conda`, 24 layers ≈ 4.1 GB compressed; the repository publishes
    `cpu`/`gpu` suffixes only, with no `arm64` variant, which makes an Apple Silicon build an emulated
    one. The health check and the `jupyter-activity-monitor-extension` package name are stated on the
    JupyterLab custom-images pages:
    <https://docs.aws.amazon.com/sagemaker/latest/dg/studio-updated-byoi-specs.html> and
    <https://docs.aws.amazon.com/sagemaker/latest/dg/studio-updated-jl-admin-guide-custom-images.html>.
  - *Idle shutdown mechanics* — per-app idle settings with `MaxIdleTimeoutInMinutes` as the admin
    ceiling, requiring SageMaker Distribution v2+ (Stage 6 step 8.1):
    <https://docs.aws.amazon.com/sagemaker/latest/dg/studio-updated-idle-shutdown.html> and
    <https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_IdleSettings.html>. Read again
    2026-11-22, when the range opened to the whole of it: `IdleTimeoutInMinutes`,
    `MinIdleTimeoutInMinutes` and `MaxIdleTimeoutInMinutes` each take 60 to 525600 minutes, and a
    space's `SpaceIdleSettings` carries `IdleTimeoutInMinutes` alone, in the same range:
    <https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_SpaceIdleSettings.html>.
  - *`sagemaker:InstanceTypes` condition key* — listed for `CreateApp`, `CreateSpace`, `UpdateSpace`
    and `CreateTrainingJob`, which is what makes Stage 6 step 3's instance ceiling reach spaces as well
    as jobs: <https://docs.aws.amazon.com/service-authorization/latest/reference/list_sagemaker.html>.
  - *The `aws-ia` module, measured* — registry name `aws-ia/sagemaker-unified-studio/aws`, v0.2.0
    (2026-07-02), providers `aws ≥ 6.51.0` / `awscc ≥ 1.89.0` / `random` / `time`; the domain is
    `aws_datazone_domain` with `domain_version = "V2"`, and the root requires `vpc_id`/`subnet_ids`
    and enables Tooling in the domain account — the single-account assumption Stage 6 verification
    (ii) is about: <https://registry.terraform.io/modules/aws-ia/sagemaker-unified-studio/aws/latest>.
  - *The associated-account half in Terraform* — the aws provider's
    `aws_datazone_environment_blueprint_configuration` takes `environment_blueprint_id`, an id its
    example resolves through a data source, and carries no `environment_role_permission_boundary`,
    which is why the module uses `awscc_datazone_environment_blueprint_configuration` instead (INT-15):
    <https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/datazone_environment_blueprint_configuration>.
    Measured 2026-08-21, when step 1.4's first apply failed twelve for twelve: the awscc resource rides
    CloudFormation's contract, whose `EnvironmentBlueprintIdentifier` is the blueprint name — the awscc
    example passes the literal `"DefaultDataLake"`, and the CFN page's separate
    `EnvironmentBlueprintId` GetAtt is the resolved id — so feeding it the data-source id made the
    handler hunt for a blueprint named like an id (`Managed Environment Blueprint with <id> doesn't
    exist`) while `get-environment-blueprint` answered for those same ids from the same profile, and a
    plain-CLI `put-environment-blueprint-configuration` for `Tooling` (id, provisioning role, boundary,
    two-subnet regional parameters) succeeded and was deleted (Lessons 30, 32). The CFN page still says
    *"only `DefaultDataLake` and `DefaultDataWarehouse` are supported"*, V1-era names a V2 domain does
    not carry. The live type schema (`describe-type`) marks `EnvironmentBlueprintIdentifier` createOnly
    and writeOnly, so name-passing is diff-safe, and `EnvironmentRolePermissionBoundary` writeOnly
    too, so boundary drift is invisible to `plan` and `./aws/studio.py` US-8 is the sentinel:
    <https://registry.terraform.io/providers/hashicorp/awscc/latest/docs/resources/datazone_environment_blueprint_configuration>
    and <https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-datazone-environmentblueprintconfiguration.html>.
  - *SMUS multi-Region IdC* (2026-04) — a domain may sit outside IdC's Region only with an external
    IdP, and TIP does not cross Regions; with the native directory the same-Region rule stands (Stage
    6 step 1.1): <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/manage-users-idc-based-domains.html>.
  - *Disabling the JupyterLab download UI* — the official, bypassable lifecycle-configuration
    mitigation open question 6 records: <https://github.com/aws-samples/sample-disable-sagemaker-jupyterlab-download>.
  - *Account pools* — CLI-only, account-agnostic project profiles; noted for a second business unit (D35),
    not adopted at N=1: <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/account-pools-create.html>.

- Athena Spark and AWS PrivateLink (2026-04-21) — the announcement that does not retire Stage 6
  decision 3 (read 2026-08-19, before the deny was written). It moves the client → session path:
  three interface endpoints — Spark Connect (`com.amazonaws.<region>.athena.sessions`), Live UI
  (`athena.dashboard`) and the Spark History Server (`athena.persistent-dashboard`), on workgroups
  running Apache Spark 3.5, the version SMUS notebooks use. It does not move where the session runs:
  there is no `NetworkConfiguration`, no subnet and no security group anywhere in the Athena Spark
  API, and the SMUS network-isolation page, current after the release, still answers VPC connectivity
  with *"use Amazon EMR or AWS Glue instead"* — the executor stays outside the customer VPC (open
  question 12). Two details argue for the deny: *"VPC endpoint policies are not supported on Athena
  Spark Connect, Live UI, or Persistent UI endpoints"* (the workaround is a policy on the Athena API
  endpoint governing `GetSessionEndpoint`/`GetResourceDashboard`), and a session URL generated inside
  a VPC *"can be accessed from that same VPC or from the public internet, but not from a different
  VPC"*, by design, for the open-the-dashboard-locally workflow. The negative control for the compute
  claim is the considerations-and-limitations page, which mentions no VPC, subnet or network
  configuration at any release version:
  <https://aws.amazon.com/about-aws/whats-new/2026/04/amazon-athena-spark-aws-privatelink/>,
  <https://docs.aws.amazon.com/athena/latest/ug/athena-spark-vpc-endpoint.html> and
  <https://docs.aws.amazon.com/athena/latest/ug/notebooks-spark-considerations-and-limitations.html>.

- The Spark-runtime block behind Stage 6 decision 1 (read 2026-08-19) — the pages that corrected the
  decision's number and added the FGAC counter-axis (the decision row carries the consequences):
  - *Spark Compute (Spark Connect)* — the notebook's per-engine limitations, identical for AWS Glue, EMR
    Serverless and EMR on EC2: *"Fine-grained access control (FGAC) is not supported. Only full-table
    access is available"*, and TIP idem; EMR Serverless on this path needs `emr-7.13.0`+ with Interactive
    Sessions and *compatibility* mode, and the SMUS-provisioned pre-initialized capacity is 1 driver +
    3 executors, released after 15 min idle:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/notebooks-spark-connect.html>.
  - *The compute-connection permission modes* — `project.spark.fineGrained` (rows/columns via SageMaker
    Catalog subscriptions) versus `project.spark.compatibility` (full-table): the EMR Serverless *Add
    compute* dialog offers both, Glue's `fineGrained` is documented for Visual ETL flows, and the
    notebook connects to an EMR-S compute of either mode through the PySpark connection type — the
    asymmetry decision 1's second reading measures:
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/adding-new-emr-serverless.html>,
    <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/compute-permissions-mode-glue.html> and
    <https://docs.aws.amazon.com/next-generation-sagemaker/latest/userguide/emr-serverless.html>.
  - *EMR Serverless interactive workloads* — the idle tail decision 1's cost side needed: a started
    interactive application maintains one pre-initialized kernel worker (4 vCPU/16 GB) even with no
    pre-initialized capacity configured, `autoStopConfig` defaults to 30 min idle, the kernel idle
    timeout is 60 min and cannot be modified, LF-enabled workloads want ≥ 28 vCPU of quota, and
    `spark.emr-serverless.lakeformation.enabled` is the LF switch:
    <https://docs.aws.amazon.com/emr/latest/EMR-Serverless-UserGuide/interactive-workloads.html>.
  - *AWS Glue pricing* — the session default the corrected row quotes: *"An Interactive Session has 5 DPU
    by default"* (× USD 0.44/DPU-h in `us-west-2` ≈ USD 2.20/h while open, billed per second):
    <https://aws.amazon.com/glue/pricing/>.

- Remote access to SageMaker spaces from a local IDE — the `sagemaker:StartSession` API behind "connect your local VS Code to a Unified Studio space", the three connection methods (deep link, AWS Toolkit, SSH), and AWS's own recommendation to scope `StartSession` by tag to a user's *own* private applications. The action matches neither `sagemaker:Create*` nor `datazone:*`, which is why Stage 1c step 7.6 names it explicitly and why `docs/plan/open-questions.md` item 14 treats it as an egress channel: <https://docs.aws.amazon.com/sagemaker/latest/dg/remote-access.html> and <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/adminguide/local-ide-support.html>.
  - The pages 6d step 7.1 consumed (read 2026-09-07):
    - *Set up remote access* (the SageMaker AI guide) — the three methods' permissions, each on a different principal: the deep link on the space or domain execution role (the portal makes the call), the Toolkit on the IdC permission set, SSH on the local credentials; the `RemoteAccess` toggle on an existing space; remote connections authenticate with IAM credentials, not IdC, and persist up to 12 h: <https://docs.aws.amazon.com/sagemaker/latest/dg/remote-access-remote-setup.html>.
    - *Set up Remote IDE* — the SSH method's `ProxyCommand` script (`aws sagemaker start-session` → `session-manager-plugin … StartSession`) and the `~/.ssh/config` entry whose `HostName` is the space ARN: <https://docs.aws.amazon.com/sagemaker/latest/dg/remote-access-local-ide-setup.html>.
    - *Connect your Remote IDE to SageMaker spaces* — the local prerequisites (Remote-SSH, the Session Manager plugin, an SSH client), the laptop's endpoint names (`ssm`, `ssm…api.aws`, `ssmmessages`, `ec2messages`), the ≥ 8 GB instance rule that names `ml.t3.medium` unsupported, and the BYOI dependencies (`curl`/`wget`, `unzip`, `tar`, `gzip`): <https://docs.aws.amazon.com/sagemaker/latest/dg/remote-access.html>.
    - *Set up Studio to run with subnets without internet access* — the space-side pair `ssm` + `ssmmessages` "in addition to the standard set", the recommended endpoint policies on `aws:PrincipalIsAWSService`, and the two private-subnet shapes: an HTTP proxy with the IDE's names allowed, or a pre-packaged VS Code server installed by a lifecycle configuration; Cursor unsupported without internet: <https://docs.aws.amazon.com/sagemaker/latest/dg/remote-access-remote-setup-vpc-subnets-without-internet-access.html> and its client half, with `remote.SSH.httpProxy` / `remote.SSH.httpsProxy`: <https://docs.aws.amazon.com/sagemaker/latest/dg/remote-access-local-ide-setup-vpc-no-internet.html>.
    - *Advanced access control* — `sagemaker:RemoteAccess` is a condition key on `CreateSpace`/`UpdateSpace` only (a kill-switch, never a per-method control), and the tag-based example keyed on `IDC_UserName`, the principal tag a persona session can carry through Identity Center's attributes for access control: <https://docs.aws.amazon.com/sagemaker/latest/dg/remote-access-remote-setup-abac.html>.
    - *VS Code remote development FAQ* — the names the remote host downloads the server from (`update.code.visualstudio.com`, `vscode.download.prss.microsoft.com`) and the marketplace pair (`marketplace.visualstudio.com`, `*.gallerycdn.vsassets.io`), and `remote.SSH.localServerDownload`, the setting that moves the download to the local machine: <https://code.visualstudio.com/docs/remote/faq>.
    - *AWS Systems Manager endpoints and quotas* — the per-Region list the SageMaker guide points the laptop at (`ssm`, `ssmmessages`, `ec2messages`, each with its `amazonaws.com` and, for `ssm`, an `api.aws` spelling): <https://docs.aws.amazon.com/general/latest/gr/ssm.html>.
    - *Attributes for access control* (IAM Identity Center) — the mechanism decision due 4's `IDC_UserName` rests on: attributes selected on the instance's *Settings → Attributes for access control* page (API `CreateInstanceAccessControlAttributeConfiguration`) arrive in the account as session tags, readable as `aws:PrincipalTag/<key>` in every IAM policy type; with the Identity Center directory as the source, the values come from the user's own attributes: <https://docs.aws.amazon.com/singlesignon/latest/userguide/attributesforaccesscontrol.html> and <https://docs.aws.amazon.com/singlesignon/latest/userguide/configure-abac.html>.
    - *`session-manager-plugin`, `websocketutil.go`* — the plugin dials with gorilla's `websocket.DefaultDialer`, whose `Proxy` is `http.ProxyFromEnvironment`: the data channel honours `HTTPS_PROXY` if the variable reaches the process, which is 7.5's measurement rather than a documented claim: <https://github.com/aws/session-manager-plugin/blob/mainline/src/websocketutil/websocketutil.go>.
  - The pages read again on 2026-11-21, for 6d 7.6 and the Toolkit's listing: *Local IDE support*, *Set up Remote IDE* and *Connect your Remote IDE*. None states that `StartSession` on a Unified Studio space refuses every client but the AWS Toolkit and the web IDEs (`SUP-397`), which domain the Toolkit lists spaces from (`SUP-398`), or the deep link's browser refresh and its 40-second limit (`SUP-399`).

- Workflows in SageMaker Unified Studio — the Workflows tool is Amazon MWAA, in both a *serverless* and a *provisioned* form, and existing MWAA environments can be connected to a project. It confirms D7/D28: the `CLAUDE.md` "workflows" feature and Stage 10's orchestration comparison are the same surface (`docs/plan/open-questions.md` item 15): <https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/workflow-orchestration.html>.

- AWS Control Tower RCP controls — the artifacts of the RCP-based controls, and `CT.STS.PV.1` in particular: the page that diagnosed the 2026-08-14 SSO lockout and sets the scope of `EnforceOrgIdentitiesOnRoleAssumption`. AWS's own trusted-identities control for STS names only `sts:AssumeRole` and `sts:SetContext`, and states why the other four are out of scope — *"the respective STS operations do not use AWS security credentials, and therefore do not include the `aws:PrincipalOrgID` condition key value in the request context"* — with `sts:SetSourceIdentity` and `sts:TagSession` excluded as well so that `AssumeRoleWithSAML` and `AssumeRoleWithWebIdentity` are not denied. The page is also the reference shape for the other five statements of the RCP — `CT.S3.PV.4`, `CT.SQS.PV.1`, `CT.KMS.PV.7` and `CT.SECRETSMANAGER.PV.1` are the same `BoolIfExists` + `StringNotEqualsIfExists` pair — and carries the `ExemptedPrincipalArns` parameter, the supported way to add a carve-out (Stage 1c step 7.8): <https://docs.aws.amazon.com/controltower/latest/controlreference/list-of-rcp-controls.html>.

- Restrictions on SSM Parameter Store parameter names — the rule Stage 2's Validation hit at
  `PutParameter`: a parameter name can't be prefixed with `aws` or `ssm`, case-insensitive, and the
  refusal arrives as `AccessDeniedException: No access to reserved parameter name`, which reads like a
  policy problem and is a naming one. This project's `awsds` prefix begins with `aws`, so Parameter
  Store is the one service where the convention of `docs/plan/conventions.md` cannot be used verbatim
  (the rule is in that file's naming section):
  <https://docs.aws.amazon.com/systems-manager/latest/userguide/sysman-parameter-name-constraints.html>.

- Parameter Store's versions page and `DeleteParameter` (read 2026-12-03, for Stage 2's reading of a
  parameter deleted and created again): a parameter is version 1 when first created, and a name can be
  created again 30 seconds after its deletion; neither page speaks of a deleted name's history:
  <https://docs.aws.amazon.com/systems-manager/latest/userguide/sysman-paramstore-versions.html>,
  <https://docs.aws.amazon.com/systems-manager/latest/APIReference/API_DeleteParameter.html>.

- `aws_organizations_organizational_unit_descendant_organizational_units` (Terraform AWS provider) —
  the data source Stage 2 verification (iv) is about: given a parent, it returns organizational units
  at any depth, unlike `aws_organizations_organizational_units`, which returns one level of children.
  That is what makes `make check-ou` see `Sandboxes` at depth 2 under `Interactive` (D23), confirmed
  against the pinned provider (aws 6.60.0) rather than taken from the page:
  <https://registry.terraform.io/providers/hashicorp/aws/latest/docs/data-sources/organizations_organizational_unit_descendant_organizational_units>.

- GitLab deployment approvals are Premium — the tier line behind both Stage 8 gates' CE fallback
  (Lesson 12; Stage 7 verification (iv) reads the running instance, this page says what to expect):
  approvals attach to *protected environments*, approver groups must be invited to the project, and an
  approved job still has to be run manually (Stage 8 steps 1.5/3.5):
  <https://docs.gitlab.com/ci/environments/deployment_approvals/>.

- GitLab manual jobs — who may run one, and when it blocks; the two facts Stage 8's CE gate shape
  stands on: *"to run a manual job, you must have permission to merge to the assigned branch"*, and
  `when: manual` outside `rules:` defaults `allow_failure: true` (an optional job that gates nothing)
  while inside `rules:` it defaults `false` and stops the pipeline (Stage 8 steps 1.5/3.5):
  <https://docs.gitlab.com/ci/jobs/job_control/>.

- GitLab Dependency Scanning is Ultimate — not available to this CE instance, so Stage 8's dependency
  gate is `pip-audit` in an ordinary job rather than the built-in analyzer (Lesson 12; Stage 8 step
  5.2): <https://docs.gitlab.com/user/application_security/dependency_scanning/>.

- GitLab pipeline Secret Detection is Free — the one built-in scanner the CE instance gets, as a
  template include (`Jobs/Secret-Detection.gitlab-ci.yml`); the dashboards above it are Ultimate
  (Stage 8 step 5.3): <https://docs.gitlab.com/user/application_security/secret_detection/pipeline/>.

- GitLab protected runners are Free — a runner marked *Protected* runs only jobs on protected
  branches/tags, in every tier, and a project runner is scoped to the projects it is registered to.
  This pair makes Stage 8's deploy runner enforceable on CE: an ordinary CI job cannot schedule onto
  the deploy credential (Stage 8 step 4.3): <https://docs.gitlab.com/ci/runners/configure_runners/>.

- ECR basic scanning — free, OS packages only (the language-package half is Stage 8's `pip-audit`),
  scan-on-push per repository filter, findings via `DescribeImageScanFindings`, and one scan per image
  per 24 hours, which is why Stage 8's gate reads the push's own scan and never triggers another
  (Stage 8 step 1.4; Stage 7 decision 2 priced the enhanced alternative):
  <https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-scanning-basic.html>.

- `pip-audit` — PyPA's dependency auditor, the open tool carrying Stage 8's dependency gate; consumes
  a requirements export (`uv export --format requirements-txt`) and queries the OSV/PyPI advisory
  databases (Stage 8 step 5.2): <https://pypi.org/project/pip-audit/>.

- ECR encryption at rest — who decrypts a pull. ECR creates two grants on the repository's KMS key
  for itself at repository creation, makes the `Decrypt` call on pulls on the caller's behalf, and the
  KMS permissions it documents (`kms:CreateGrant`, `RetireGrant`, `DescribeKey`) belong to the
  principal *creating or deleting the repository* — a pulling principal, cross-account included, needs
  the repository policy and no `kms:Decrypt` (Stage 9 step 7.3 records the non-grant):
  <https://docs.aws.amazon.com/AmazonECR/latest/userguide/encryption-at-rest.html>.

- Deploying a model version from a different account — the reference shape for Stage 9 step 3 and
  its vend amendment (4.6): cross-account deployment needs three resource policies — on the model
  package group, on the ECR repository of the inference image, and on the S3 (and KMS) of the model
  artifacts (INT-07's registry half; INT-04):
  <https://docs.aws.amazon.com/sagemaker/latest/dg/model-registry-deploy-xaccount.html>.

- `PutModelPackageGroupPolicy` — the resource policy on a model package group (≤ 20 480 bytes), the
  API behind D28 item 6; Terraform exposes it as `aws_sagemaker_model_package_group_policy` (Stage 9
  step 3.2):
  <https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_PutModelPackageGroupPolicy.html> and
  <https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/sagemaker_model_package_group_policy>.

- Athena workgroups — override client-side settings; the behaviour Stage 9's workgroup boundary
  stands on: with the override on, *"Athena uses the workgroup's settings for all queries that run in
  the workgroup, including the settings for query results location, expected bucket owner,
  encryption, and control of objects written"*, and a query that asks for its own location *runs,
  with the workgroup's settings used*. One location per workgroup, which is why the per-principal
  result prefix became an enforced results zone (Stage 9 steps 1.2/5.4, verification (vi)):
  <https://docs.aws.amazon.com/athena/latest/ug/workgroups-settings-override.html>.

- Lake Formation cross-account data sharing — the mechanism of Stage 9's producer path, and the
  reason the grant is two steps: grants go to external accounts, organizations or OUs (named resources
  or LF-TBAC, version 3+ for org/OU grants); a grantee in the same organization sees the share
  immediately, with no invitation to accept; integrated services (Athena) require resource links on
  the consumer side; and the consumer's own admin regrants received permissions to local principals
  (Stage 9 steps 2.1-2.3, `DT-6`'s pending-invitation check):
  <https://docs.aws.amazon.com/lake-formation/latest/dg/cross-account-permissions.html>.

- CloudWatch agent configuration file, the `logs` section — every field of the config the Stage 4
  WireGuard host writes in its user data: `agent.run_as_user` (optional, root when absent), and
  `logs.logs_collected.files.collect_list[]` with `file_path`, `log_group_name`, `log_stream_name` —
  where `{instance_id}`, `{hostname}`, `{local_hostname}` and `{ip_address}` are the substitutions
  allowed in the stream name — and `timezone`, whose only valid values are `UTC` and `Local`. On start
  the agent copies each configuration into `…/etc/amazon-cloudwatch-agent.d/` prefixed `file_` for a
  local source and `ssm_` for a Parameter Store one, so the prefix says where the running
  configuration came from:
  <https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Agent-Configuration-File-Details.html>.
  Unverified: the `amazon-cloudwatch-agent-ctl -a fetch-config -m ec2 -s -c file:…` invocation
  itself, whose page did not render on three fetch attempts (2026-08-16); the user data reports that
  command's exit status and follows it with `-a status`, so the first boot answers it.

- AWS Price List bulk API, the Amazon Bedrock offer files for `us-west-2` and `sa-east-1` (read
  2026-08-21, both published `2026-08-20`): the measured source of `docs/PRICING.md` §5's Bedrock
  rows, owed before the Stage 6 step 1.4 apply because decision 5 put `AmazonBedrockGenerativeAI` in
  category 1. Two readings from the files themselves: the `us-west-2` file carries no `output-tokens`
  usagetype for any Claude model (the current models are reached through cross-region inference
  profiles, whose SKUs publish under the profile's home region), and the `sa-east-1` file carries no
  Claude and no Nova model at all — so §9's "what moving to São Paulo would change" is, for Bedrock, a
  change of *model* rather than of price. The endpoint needs no credentials:
  <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonBedrock/current/us-west-2/index.json>.

- AWS Price List bulk API, the **`AmazonBedrockFoundationModels`** offer file for `us-west-2` (read
  2026-09-11, published `2026-09-11T12:44:10Z`): the offer code that actually carries the modern Claude
  models, one `servicename` per model, which is why `docs/PRICING.md` §5's Claude rows were legacy SKUs
  from 2026-08-21 until Stage 6e step 0.4 corrected them. The `AmazonBedrock` file above carries none of
  them:
  <https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonBedrockFoundationModels/current/us-west-2/index.json>.

- KMS pricing and key rotation — the unit billed is a key *version*, not a key (read 2026-08-21, from
  the Stage 6 plan review). The bulk API prices SKU `us-west-2-KMS-Keys` as *"$1 per customer managed
  KMS key version"*, and the rotation page turns that into a multi-year number: a rotation-enabled CMK
  bills 1 version in its first year, 2 after its first rotation, 3 after its second, and is capped
  there. Every CMK in this design set `enable_key_rotation = true` with no `rotation_period_in_days`
  — the 365-day default, measured live as `True 365` on every key the same day — until Stage 12
  decision due 5 turned it off on 2026-12-02, so `docs/PRICING.md` §2's count cell was a year-one figure
  and `docs/plan/cost-model.md`'s Floor row carried the consequence. Recorded as a rule rather than as an API rate, so §0's claim that every
  number in that file came from the bulk API stays true:
  <https://aws.amazon.com/kms/pricing/> and
  <https://docs.aws.amazon.com/kms/latest/developerguide/rotate-keys.html>.

- KMS keys' fee and rotation, read 2026-11-30 for Stage 12 decision due 5. The pricing page above,
  re-read: a key pending deletion bills nothing, a cancelled deletion bills as though it was never
  scheduled, and AWS managed keys bill no monthly fee. The 7 to 30 day waiting period of a deletion:
  <https://docs.aws.amazon.com/kms/latest/developerguide/deleting-keys.html>. `RotationPeriodInDays`,
  90 to 2560 days, default 365:
  <https://docs.aws.amazon.com/kms/latest/APIReference/API_EnableKeyRotation.html>. Config's
  `cmk-backing-key-rotation-enabled`, which checks only that rotation is enabled and takes no parameter:
  <https://docs.aws.amazon.com/config/latest/developerguide/cmk-backing-key-rotation-enabled.html>.
  Security Hub's `KMS.4`, the control on that rule:
  <https://docs.aws.amazon.com/securityhub/latest/userguide/kms-controls.html>.

- KMS on-demand and manual rotation, read 2026-12-02 for Stage 12 decision due 5. `RotateKeyOnDemand`
  rotates a customer managed key whether or not automatic rotation is enabled, up to 25 times per key,
  leaves any automatic schedule as it was, and needs `kms:RotateKeyOnDemand` in the key policy:
  <https://docs.aws.amazon.com/kms/latest/developerguide/rotating-keys-on-demand.html> and
  <https://docs.aws.amazon.com/kms/latest/APIReference/API_RotateKeyOnDemand.html>. Each completed
  rotation, `AUTOMATIC` or `ON_DEMAND`:
  <https://docs.aws.amazon.com/kms/latest/APIReference/API_ListKeyRotations.html>. A new key behind the
  alias, the old one kept enabled to decrypt what it encrypted:
  <https://docs.aws.amazon.com/kms/latest/developerguide/rotate-keys-manually.html>. The pricing page
  above bills an on-demand rotation as it bills an automatic one, and the rotation page dates a re-enabled
  rotation from the new enable date.

- `uv` in the `base` image — the five sources behind its layer (read 2026-08-21, to answer *"install
  the latest uv"*). The latest is `0.12.5`, published 2026-08-14, the version this repository's own
  tooling runs on (`CLAUDE.md`) — a coincidence, not a constraint:
  <https://github.com/astral-sh/uv/releases/tag/0.12.5>. The image was never without uv: the
  distribution's own resolved environment — the `@EXPLICIT` list the `4.3.0-cpu` tag is built from —
  pins `uv-0.11.28` from conda-forge at line 913, so this is a version move inside an existing package
  and not an install, and a second binary under `/opt` would have left two `uv` whose answers depend
  on which PATH asks (Lesson 33):
  <https://github.com/aws/sagemaker-distribution/blob/main/build_artifacts/v4/v4.3/v4.3.0/cpu.env.out>.
  conda-forge publishes `0.12.5` for `linux-64` with dependencies `__glibc >=2.17`, `libgcc >=15` and
  `libstdcxx >=15`, all satisfied at 15.2.0 in this image, so the move costs nothing else:
  <https://anaconda.org/conda-forge/uv>. `--freeze-installed` cannot express what it looks like it
  expresses: `create_install_request` emits a `Freeze` job for *every* package in the prefix with no
  exemption for the specs on the command line, so the flag would have frozen `uv` itself — an
  unsolvable request or a silent no-op, indistinguishable afterwards from protection; the guarantee is
  a before/after reading of `$MAMBA_ROOT_PREFIX/conda-meta` instead:
  <https://github.com/mamba-org/mamba/blob/main/libmamba/src/api/install.cpp>. Two readings from uv's
  own source: `system_config_file` tries `XDG_CONFIG_DIRS` and falls back to `/etc/uv/uv.toml`, which
  is why the CodeArtifact default is written there to be *discovered* rather than forced through
  `UV_CONFIG_FILE` (`--config-file` replaces discovery and would silence a data scientist's own project
  config); and `uv-static`'s `EnvVars` confirms `UV_SYSTEM_CERTS` and `UV_PYTHON_DOWNLOADS` while
  containing no `UV_VERSION`, which is what makes the build argument of that name safe:
  <https://github.com/astral-sh/uv/blob/0.12.5/crates/uv-dirs/src/lib.rs> and
  <https://github.com/astral-sh/uv/blob/0.12.5/crates/uv-static/src/env_vars.rs>. Astral's static
  binary was measured and not used: `uv-x86_64-unknown-linux-gnu.tar.gz` at
  `sha256:68a509da24b06b4223a1c0175fb5eb5bc79342b76cbeff0cfe51ac3f5b17b6b2`.

- The `base` image on SageMaker Distribution `4.5.2-cpu` — the sources behind the pin and the `uv`
  layer (read 2026-10-10, for `default-v0.5.0`). The public registry, anonymously: a pull token, then
  the tag list (`4.5.0`/`4.5.1`/`4.5.2-cpu` published, no 4.6 or 5.x) and the manifests, whose sha256
  is the pin because the registry sends no `Docker-Content-Digest` header; `4.5-cpu` and `4.5.2-cpu`
  are the same manifest, `sha256:e4ca47c4…476b`, built 2026-09-23, 24 layers, ~3.74 GB compressed:
  <https://public.ecr.aws/token/?scope=repository:sagemaker/sagemaker-distribution:pull> and
  <https://public.ecr.aws/v2/sagemaker/sagemaker-distribution/tags/list>. The distribution's own build
  artifacts: `cpu.env.out` pins `uv-0.12.17` at line 923, libgcc/libstdcxx 16.2.0 (from 15.2.0),
  Python 3.12.14 and `jupyter-activity-monitor-extension` 0.3.2; `cpu.env.in` asks for
  `uv >=0.12.15,<0.13.0`; the Dockerfile now clones two GitHub repositories of agent skills into
  `/etc/sagemaker-ui/skills`, appends `/home/sagemaker-user/.local/bin` to `PATH`, and no longer
  disables the `jupyter-collaboration` extensions; `RELEASE.md` of 4.5.0/4.5.1/4.5.2 gives boto3
  1.43.56/1.43.75/1.43.75 and uv 0.12.9/0.12.15/0.12.17:
  <https://github.com/aws/sagemaker-distribution/blob/main/build_artifacts/v4/v4.5/v4.5.2/cpu.env.out>,
  <https://github.com/aws/sagemaker-distribution/blob/main/build_artifacts/v4/v4.5/v4.5.2/cpu.env.in>,
  <https://github.com/aws/sagemaker-distribution/blob/main/build_artifacts/v4/v4.5/v4.5.2/Dockerfile> and
  <https://github.com/aws/sagemaker-distribution/blob/main/build_artifacts/v4/v4.5/v4.5.2/RELEASE.md>.
  conda-forge's `uv` packages for `linux-64`, with each build's dependencies — `0.13.0` published
  2026-10-10, `0.12.24` the day before: <https://api.anaconda.org/package/conda-forge/uv>. uv's
  changelogs: `0.13.0` carries breaking changes, and `0.12.6`..`0.12.24` none, while still naming
  `UV_SYSTEM_CERTS` at `0.12.24`: <https://github.com/astral-sh/uv/blob/main/CHANGELOG.md> and
  <https://github.com/astral-sh/uv/blob/main/changelogs/0.12.x.md>.
- The SageMaker Distribution's releases (read 2026-10-11, for a question about a "4.15"): the newest
  forty run from `3.9.13` to `4.5.2`, the last published 2026-10-07 for every maintained minor at once
  (`3.9.14`, `4.0.13` … `4.5.2`), and no `4.6`, `5.x` or `4.15` exists:
  <https://api.github.com/repos/aws/sagemaker-distribution/releases>.
- The sources of `docs/plan/upstream-releases.md`, read 2026-10-18: AWS What's New through its
  directory API, the list of releases since 2026-08-01:
  <https://aws.amazon.com/api/dirs/items/search?item.directoryId=whats-new-v2&sort_by=item.additionalFields.postDateTime&sort_order=desc&size=100&item.locale=en_US&page=0>;
  botocore's changelog and its PyPI upload dates, which date each API change:
  <https://github.com/boto/botocore/blob/develop/CHANGELOG.rst>, <https://pypi.org/pypi/botocore/json>;
  DataZone's model in botocore:
  <https://github.com/boto/botocore/blob/develop/botocore/data/datazone/2018-05-10/service-2.json>; the
  AWS CLI v2 changelog, where 2.38.0 turns the CRT S3 transfer client on:
  <https://github.com/aws/aws-cli/blob/v2/CHANGELOG.rst>; the policy generator's catalogue of actions and
  condition keys, where `airflow-serverless` carries only the tag keys and `sagemaker:InstanceTypes` is
  SageMaker's only instance key: <https://awspolicygen.s3.amazonaws.com/js/policies.js>. Bedrock product
  attributes in Cost Explorer and Budgets:
  <https://aws.amazon.com/about-aws/whats-new/2026/10/aws-bedrock-attributes-in-cost-explorer/>. GuardDuty
  through Organizations policies: <https://aws.amazon.com/about-aws/whats-new/2026/10/guardduty-org-enablement-policies/>.
  Network access controls for the Identity Store:
  <https://aws.amazon.com/about-aws/whats-new/2026/10/aws-identity-store-network-controls/>.

- The sources of `docs/plan/upstream-releases.md`'s reading of 2026-11-13: What's New through the directory API
  of the entry above; botocore's changelog from 1.43.123 to 1.44.2, its PyPI upload dates, and its models
  compared between the tags `1.43.122` and `1.44.2`: <https://github.com/boto/botocore/blob/develop/CHANGELOG.rst>,
  <https://pypi.org/pypi/botocore/json>,
  <https://github.com/boto/botocore/blob/1.44.2/botocore/data/datazone/2018-05-10/service-2.json>,
  <https://github.com/boto/botocore/blob/1.44.2/botocore/data/sso-admin/2020-07-20/service-2.json>; the AWS CLI
  v2 changelog to 2.40.2: <https://github.com/aws/aws-cli/blob/v2/CHANGELOG.rst>. IAM Identity Center's network
  controls, on the guide's PrivateLink page: `VpceAccessRequired`, the endpoints a workforce sign-in uses, the
  lockout check and the SCP key `sso:VpceAccessRequired`:
  <https://docs.aws.amazon.com/singlesignon/latest/userguide/vpc-interface-endpoints.html>; the guide's document
  history, which does not name them: <https://docs.aws.amazon.com/singlesignon/latest/userguide/doc-history.html>.
  Security Hub CSPM through Organizations declarative policies:
  <https://aws.amazon.com/about-aws/whats-new/2026/11/security-hub-cspm-org-policies/>. CloudWatch Logs'
  account-level retention policies:
  <https://aws.amazon.com/about-aws/whats-new/2026/11/amazon-cloudwatch-log-retention/>. Claude Fable 5.2 on
  Bedrock, and AgentCore's Web Search API and Web Answer:
  <https://aws.amazon.com/about-aws/whats-new/2026/11/claude-fable-5-2-aws/>,
  <https://aws.amazon.com/about-aws/whats-new/2026/11/amazon-bedrock-agentcore-web-search-api/>,
  <https://aws.amazon.com/about-aws/whats-new/2026/11/web-answer-amazon-bedrock/>.

- IAM's Access Troubleshooter (preview): the authorization id an access denied error carries,
  `GetRequestAuthorizationDetails` in the Region of the denial, the 24 hours the details are kept, and the cases
  with no id, read for Stage 8 decision 29 on 2026-10-30:
  <https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_access-denied-authorization-id.html>; the API:
  <https://docs.aws.amazon.com/iam-toolbox/latest/APIReference/API_GetRequestAuthorizationDetails.html>.

- AWS's vulnerability reporting (read 2026-11-14, for Stage 19 decision 17 (d), the accounts having no
  Premium Support subscription): the Vulnerability Disclosure Program on HackerOne, or
  AWS Security's e-mail address, which the page names, for a submission outside it; a human acknowledgement within 24 hours; no
  support plan named; nothing disclosed publicly before AWS addresses the report:
  <https://aws.amazon.com/security/vulnerability-reporting/>.

- **The retention of the log groups MWAA Serverless creates, and CloudWatch Logs' controls for it (read
  2026-11-16, for [Stage 19](plan/stages/stage-19-smus-native-data-product.md) decision 27).** A
  workflow's execution role sends task logs to a log group the customer provides:
  <https://docs.aws.amazon.com/mwaa/latest/mwaa-serverless-userguide/get-started-execution-role.html>;
  `CreateWorkflow`'s `LoggingConfiguration` is optional, and `LogGroupName` is required within it:
  <https://docs.aws.amazon.com/mwaa-serverless/latest/APIReference/API_CreateWorkflow.html>,
  <https://docs.aws.amazon.com/mwaa-serverless/latest/APIReference/API_LoggingConfiguration.html>. A log
  group keeps its events indefinitely by default, and an account-level retention policy
  (`PutAccountPolicy` with `RETENTION_POLICY`: the whole account or log group name prefixes, up to 20 per
  Region, 30 to 3653 days or `NEVER_EXPIRE`, `RETROACTIVE` or `NEW_ONLY`, in effect 24 hours after it is
  put) replaces a group's own retention in both directions:
  <https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Working-with-log-groups-and-streams.html>,
  <https://docs.aws.amazon.com/AmazonCloudWatchLogs/latest/APIReference/API_PutAccountPolicy.html>.
  AWS's baseline control asks 365 days by default and passes a group that never expires:
  <https://docs.aws.amazon.com/config/latest/developerguide/cw-loggroup-retention-period-check.html>,
  <https://docs.aws.amazon.com/securityhub/latest/userguide/cloudwatch-controls.html> (`CloudWatch.16`).
  The older remediation, an EventBridge rule on `CreateLogGroup` starting a Lambda function that sets the
  retention, existing groups included (AWS blog, 2022):
  <https://aws.amazon.com/blogs/infrastructure-and-automation/reduce-log-storage-costs-by-automating-retention-settings-in-amazon-cloudwatch>.

- **The AWS provider's road to `RETENTION_POLICY` (read 2026-11-19, for
  [Stage 19](plan/stages/stage-19-smus-native-data-product.md) decision 27 (d) and `EXC-25`).** The
  releases, 6.73.0 (2026-11-11) the newest: <https://github.com/hashicorp/terraform-provider-aws/releases>.
  `aws_cloudwatch_log_account_policy` validates `policy_type` against the Go SDK's `PolicyType` enum:
  <https://github.com/hashicorp/terraform-provider-aws/blob/main/internal/service/logs/account_policy.go>.
  The enum gains `RETENTION_POLICY` in `service/cloudwatchlogs` v1.91.0 (2026-10-30):
  <https://github.com/aws/aws-sdk-go-v2/blob/main/service/cloudwatchlogs/CHANGELOG.md> and
  <https://github.com/aws/aws-sdk-go-v2/blob/main/service/cloudwatchlogs/types/enums.go>. The provider pins
  v1.90.2 at `v6.73.0` and on `main`:
  <https://github.com/hashicorp/terraform-provider-aws/blob/v6.73.0/go.mod>. A draft PR documents the type
  and moves no dependency: <https://github.com/hashicorp/terraform-provider-aws/pull/50873>.
- Amazon S3's data consistency model, which calls bucket configurations eventually consistent and gives a
  wait figure for versioning alone, and the default-encryption page and the `PutBucketEncryption` API
  reference, which state no delay after a change (read 2026-12-02, Stage 12 step 11.3.2, `SUP-494`):
  <https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html#ConsistencyModel>,
  <https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-encryption.html> and
  <https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutBucketEncryption.html>.
- AWS KMS's `DescribeKey` reference, which says AWS services use it to create AWS managed keys from a
  predefined alias, and the concepts page on AWS managed keys (read 2026-12-03, Stage 12 step 11.3.2,
  `SUP-495`): <https://docs.aws.amazon.com/kms/latest/APIReference/API_DescribeKey.html> and
  <https://docs.aws.amazon.com/kms/latest/developerguide/concepts.html>.
- IAM's page on troubleshooting access denied error messages, which says that when several policy types
  deny a request the message names one of them, without saying which (read 2026-12-03, Stage 12 step
  11.3.2, `SUP-497`): <https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_access-denied.html>.

- CloudWatch Logs `DisassociateKmsKey` API reference (Stage 12 step 11.1, `SUP-498`): events written under
  the disassociated key stay readable while CloudWatch Logs can use the key; the page names no pending
  deletion: <https://docs.aws.amazon.com/AmazonCloudWatchLogs/latest/APIReference/API_DisassociateKmsKey.html>.

- Encrypting log data in CloudWatch Logs with AWS KMS (Stage 12 step 11.1, `SUP-498`): log data under a key
  that is disabled or deleted cannot be read; the page says nothing of a key pending deletion:
  <https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/encrypt-log-data-kms.html>.

## Databricks

The pages behind [`DATABRICKS.md`](DATABRICKS.md), grouped by the section of the Databricks on AWS docs they come from.

- **Platform, runtime and feature release notes** (read 2026-10-16, for the comparison with SageMaker Unified Studio in [`DATABRICKS.md`](DATABRICKS.md)): <https://docs.databricks.com/aws/en/release-notes/product/2026/march>; <https://docs.databricks.com/aws/en/release-notes/product/2026/july>; <https://docs.databricks.com/aws/en/release-notes/product/2025/june>; <https://docs.databricks.com/aws/en/release-notes/product/2025/november>; <https://docs.databricks.com/aws/en/release-notes/product/2024/december>; <https://docs.databricks.com/aws/en/release-notes/product/2025/february>; <https://docs.databricks.com/aws/en/release-notes/product/2026/june>; <https://docs.databricks.com/aws/en/release-notes/product/2024/june>; <https://docs.databricks.com/aws/en/release-notes/runtime>; <https://docs.databricks.com/aws/release-notes/runtime/databricks-runtime-ver>; <https://docs.databricks.com/aws/en/release-notes/runtime/17.3lts-ml>; <https://docs.databricks.com/aws/en/release-notes/runtime/16.4lts>; <https://docs.databricks.com/aws/en/release-notes/runtime/17.3lts>; <https://docs.databricks.com/aws/en/release-notes/runtime/19>; <https://docs.databricks.com/aws/en/release-notes/runtime/18.0>; <https://docs.databricks.com/aws/en/release-notes/serverless/environment-version/>; <https://docs.databricks.com/aws/en/release-notes/product/2026/may>; <https://docs.databricks.com/release-notes/product/>; <https://docs.databricks.com/aws/en/release-notes/product/2025/january>; <https://docs.databricks.com/aws/en/release-notes/product/2025/march>; <https://docs.databricks.com/aws/en/release-notes/product/2025/april>; <https://docs.databricks.com/aws/en/release-notes/product/2025/may>; <https://docs.databricks.com/aws/en/release-notes/product/2025/july>; <https://docs.databricks.com/aws/en/release-notes/product/2025/august>; <https://docs.databricks.com/aws/en/release-notes/product/2025/september>; <https://docs.databricks.com/aws/en/release-notes/product/2025/october>; <https://docs.databricks.com/aws/en/release-notes/product/2025/december>; <https://docs.databricks.com/aws/en/release-notes/product/2026/january>; <https://docs.databricks.com/aws/en/release-notes/product/2026/february>; <https://docs.databricks.com/aws/en/release-notes/product/2026/april>; <https://docs.databricks.com/aws/en/release-notes/runtime/18lts>; <https://docs.databricks.com/aws/en/release-notes/product/>; <https://docs.databricks.com/aws/en/release-notes/product/2026/october>; <https://docs.databricks.com/aws/en/release-notes/unity-gateway>; <https://docs.databricks.com/aws/release-notes/dev-tools/bundles>; <https://docs.databricks.com/aws/en/release-notes/lakebase>; <https://docs.databricks.com/aws/en/release-notes>; <https://docs.databricks.com/aws/en/release-notes/product/2026/august>; <https://docs.databricks.com/aws/en/release-notes/product/2026/september>; <https://docs.databricks.com/aws/en/release-notes/dev-tools>; <https://docs.databricks.com/aws/en/release-notes/runtime/19ml>; <https://docs.databricks.com/aws/en/release-notes/release-types>.

- **Notebooks, Git folders and workspace files** (read 2026-10-16, for the comparison with SageMaker Unified Studio in [`DATABRICKS.md`](DATABRICKS.md)): <https://docs.databricks.com/aws/en/notebooks/>; <https://docs.databricks.com/notebooks/new-cell-ui-orientation.html>; <https://docs.databricks.com/en/notebooks/notebook-ui.html>; <https://docs.databricks.com/aws/en/notebooks/basic-editing>; <https://docs.databricks.com/aws/en/notebooks/notebooks-code>; <https://docs.databricks.com/aws/en/notebooks/notebook-format>; <https://docs.databricks.com/aws/en/notebooks/notebook-export-import>; <https://docs.databricks.com/aws/notebooks/ipython-kernel>; <https://docs.databricks.com/aws/en/notebooks/run-notebook>; <https://docs.databricks.com/en/notebooks/notebook-assistant-faq>; <https://docs.databricks.com/aws/en/notebooks/code-assistant>; <https://docs.databricks.com/aws/notebooks/use-databricks-assistant>; <https://docs.databricks.com/aws/en/notebooks/ds-agent>; <https://docs.databricks.com/aws/en/repos/what-happened-repos>; <https://docs.databricks.com/aws/repos>; <https://docs.databricks.com/aws/en/repos/git-folders-concepts>; <https://docs.databricks.com/aws/repos/repos-setup>; <https://docs.databricks.com/aws/en/repos/git-operations-with-repos>; <https://docs.databricks.com/aws/en/repos/limits>; <https://docs.databricks.com/aws/en/repos/supported-artifact-types>; <https://docs.databricks.com/aws/en/repos/ci-cd>; <https://docs.databricks.com/aws/files/workspace>; <https://docs.databricks.com/aws/en/files/workspace-interact>.

- **Developer tools: the CLI, Declarative Automation Bundles, Databricks Connect, the VS Code extension, the SSH tunnel and CI/CD** (read 2026-10-16, for the comparison with SageMaker Unified Studio in [`DATABRICKS.md`](DATABRICKS.md)): <https://docs.databricks.com/aws/en/dev-tools/bundles/faqs>; <https://docs.databricks.com/aws/en/dev-tools/ssh-tunnel>; <https://docs.databricks.com/aws/en/dev-tools/remote-development>; <https://docs.databricks.com/aws/en/dev-tools/cli/reference/ssh-commands>; <https://docs.databricks.com/aws/en/dev-tools/ide-tools>; <https://docs.databricks.com/dev-tools/databricks-connect-ref.html>; <https://docs.databricks.com/aws/en/dev-tools/databricks-connect/requirements>; <https://docs.databricks.com/aws/dev-tools/vscode-ext>; <https://docs.databricks.com/aws/en/dev-tools/vscode-ext/databricks-connect>; <https://docs.databricks.com/en/dev-tools/vscode-ext/dev-tasks/notebooks.html>; <https://docs.databricks.com/dev-tools/databricks-connect/python/jupyterlab.html>; <https://docs.databricks.com/aws/dev-tools/databricks-connect/python/jupyter-notebook>; <https://docs.databricks.com/dev-tools/pycharm.html>; <https://docs.databricks.com/aws/dev-tools/databricks-connect/python/pycharm>; <https://docs.databricks.com/aws/en/dev-tools/bundles/resources>; <https://docs.databricks.com/aws/en/dev-tools/terraform/>; <https://docs.databricks.com/aws/en/dev-tools/bundles/resources#dashboards>; <https://docs.databricks.com/aws/en/dev-tools/bundles>; <https://docs.databricks.com/aws/en/dev-tools/databricks-apps/>; <https://docs.databricks.com/aws/en/dev-tools/databricks-apps/key-concepts>; <https://docs.databricks.com/aws/en/dev-tools/databricks-apps/deploy>; <https://docs.databricks.com/aws/en/dev-tools/bundles/mlops-stacks>; <https://docs.databricks.com/en/dev-tools/bundles/settings.html>; <https://docs.databricks.com/aws/en/dev-tools/bundles/reference>; <https://docs.databricks.com/aws/dev-tools/bundles/resources>; <https://docs.databricks.com/aws/dev-tools/bundles/deployment-modes>; <https://docs.databricks.com/en/dev-tools/cli/bundle-commands.html>; <https://docs.databricks.com/aws/en/dev-tools/bundles/work-tasks>; <https://docs.databricks.com/aws/en/dev-tools/bundles/migrate-resources>; <https://docs.databricks.com/aws/en/dev-tools/bundles/templates>; <https://docs.databricks.com/aws/dev-tools/bundles/workspace-deploy>; <https://docs.databricks.com/aws/dev-tools/ci-cd/github>; <https://docs.databricks.com/aws/en/dev-tools/ci-cd/azure-devops>; <https://docs.databricks.com/aws/en/dev-tools/ci-cd/jenkins>; <https://docs.databricks.com/aws/en/dev-tools/ci-cd>; <https://docs.databricks.com/aws/en/dev-tools/bundles/authentication>; <https://docs.databricks.com/aws/en/dev-tools/auth/oauth-federation>; <https://docs.databricks.com/aws/en/dev-tools/ci-cd/flows>; <https://docs.databricks.com/aws/en/dev-tools/terraform>; <https://docs.databricks.com/aws/en/dev-tools/databricks-apps/cicd-github-actions>; <https://docs.databricks.com/aws/en/dev-tools/bundles/apps-tutorial>; <https://docs.databricks.com/aws/en/developers/best-practices>.

- **Compute: classic and serverless, policies, libraries, init scripts, Container Services and the runtimes** (read 2026-10-16, for the comparison with SageMaker Unified Studio in [`DATABRICKS.md`](DATABRICKS.md)): <https://docs.databricks.com/aws/compute/simple-form>; <https://docs.databricks.com/aws/compute/serverless>; <https://docs.databricks.com/aws/compute/web-terminal>; <https://docs.databricks.com/en/compute/configure>; <https://docs.databricks.com/aws/en/compute/serverless/sandbox>; <https://docs.databricks.com/aws/en/compute/serverless/sandbox-usage-guide>; <https://docs.databricks.com/aws/en/compute/serverless/dependencies>; <https://docs.databricks.com/aws/en/compute/environments-mode>; <https://docs.databricks.com/aws/compute/custom-containers>; <https://docs.databricks.com/aws/en/compute/custom-containers-standard>; <https://docs.databricks.com/compute/serverless/limitations.html>; <https://docs.databricks.com/aws/en/compute/use-compute>; <https://docs.databricks.com/aws/en/compute/pool-index>; <https://docs.databricks.com/aws/compute/access-mode-limitations>; <https://docs.databricks.com/aws/en/compute/serverless/limitations>; <https://docs.databricks.com/aws/en/compute/sql-warehouse/real-time-pricing>; <https://docs.databricks.com/aws/en/compute/serverless/gpu>; <https://docs.databricks.com/compute/instance-profiles.html>; <https://docs.databricks.com/aws/en/serverless-compute/>; <https://docs.databricks.com/aws/en/init-scripts/>; <https://docs.databricks.com/aws/en/init-scripts/global>; <https://docs.databricks.com/aws/en/libraries/index.html>; <https://docs.databricks.com/aws/libraries/notebooks-python-libraries>; <https://docs.databricks.com/aws/en/libraries/cluster-libraries>; <https://docs.databricks.com/aws/en/runtime/photon>.

- **Lakeflow Jobs** (read 2026-10-16, for the comparison with SageMaker Unified Studio in [`DATABRICKS.md`](DATABRICKS.md)): <https://docs.databricks.com/aws/en/jobs/compute>; <https://docs.databricks.com/aws/en/jobs/index.html>; <https://docs.databricks.com/aws/en/jobs/how-to/use-airflow-with-jobs>; <https://docs.databricks.com/jobs/configure-task>; <https://docs.databricks.com/en/jobs/control-flow>; <https://docs.databricks.com/aws/en/jobs/tasks/run-job>; <https://docs.databricks.com/aws/en/jobs/triggers>; <https://docs.databricks.com/aws/en/jobs/trigger-table-update>; <https://docs.databricks.com/en/jobs/settings.html>; <https://docs.databricks.com/aws/en/jobs/repair-job-failures>; <https://docs.databricks.com/aws/en/jobs/notifications>; <https://docs.databricks.com/aws/jobs/run-serverless-jobs>; <https://docs.databricks.com/aws/en/jobs/monitor>; <https://docs.databricks.com/aws/en/jobs/tasks/dbt>; <https://docs.databricks.com/aws/en/jobs/tasks/dbt-platform>; <https://docs.databricks.com/aws/en/jobs/tasks/dashboard>; <https://docs.databricks.com/aws/en/jobs/tasks/powerbi>; <https://docs.databricks.com/aws/en/jobs/create-run-jobs>; <https://docs.databricks.com/aws/en/jobs/git>; <https://docs.databricks.com/en/jobs/advanced.html>.

- **ETL and storage: Lakeflow pipelines, Designer, Photon, data quality, Delta and Iceberg tables, volumes, DBFS and predictive optimization** (read 2026-10-16, for the comparison with SageMaker Unified Studio in [`DATABRICKS.md`](DATABRICKS.md)): <https://docs.databricks.com/aws/en/ldp/concepts/where-is-dlt>; <https://docs.databricks.com/aws/en/ldp/best-practices>; <https://docs.databricks.com/en/ldp/concepts/>; <https://docs.databricks.com/aws/en/ldp/concepts/pipelines>; <https://docs.databricks.com/aws/en/ldp/expectations>; <https://docs.databricks.com/aws/en/ldp/multi-file-editor>; <https://docs.databricks.com/en/ldp/serverless>; <https://docs.databricks.com/aws/en/designer/what-is-lakeflow-designer>; <https://docs.databricks.com/aws/en/designer>; <https://docs.databricks.com/aws/en/data-engineering>; <https://docs.databricks.com/aws/en/data-quality-monitoring>; <https://docs.databricks.com/aws/en/data-quality-monitoring/anomaly-detection/>; <https://docs.databricks.com/aws/en/delta/uniform>; <https://docs.databricks.com/aws/en/delta/iceberg-reads>; <https://docs.databricks.com/aws/en/delta/clustering>; <https://docs.databricks.com/aws/en/lakehouse-architecture/deployment-guide/iac>; <https://docs.databricks.com/aws/en/lakehouse-architecture/deployment-guide/storage>; <https://docs.databricks.com/aws/en/lakehouse-architecture/deployment-guide/network>; <https://docs.databricks.com/aws/iceberg>; <https://docs.databricks.com/aws/tables/managed>; <https://docs.databricks.com/aws/tables/row-and-column-filters>; <https://docs.databricks.com/aws/en/tables/compatibility-mode>; <https://docs.databricks.com/aws/en/volumes/volume-files>; <https://docs.databricks.com/aws/en/volumes>; <https://docs.databricks.com/aws/volumes/managed-vs-external>; <https://docs.databricks.com/aws/en/dbfs/>; <https://docs.databricks.com/aws/en/dbfs/dbfs-root>; <https://docs.databricks.com/aws/en/storage/default-storage>; <https://docs.databricks.com/aws/optimizations/predictive-optimization>.

- **Ingestion: Lakeflow Connect, Auto Loader, COPY INTO, Zerobus and the streaming sources** (read 2026-10-16, for the comparison with SageMaker Unified Studio in [`DATABRICKS.md`](DATABRICKS.md)): <https://docs.databricks.com/aws/en/ingestion/overview>; <https://docs.databricks.com/aws/en/ingestion/lakeflow-connect/>; <https://docs.databricks.com/aws/en/ingestion/lakeflow-connect/saas-overview>; <https://docs.databricks.com/aws/en/ingestion/lakeflow-connect/cdc-overview>; <https://docs.databricks.com/aws/en/ingestion/lakeflow-connect/query-based-overview>; <https://docs.databricks.com/aws/en/ingestion/lakeflow-connect/zerobus-overview>; <https://docs.databricks.com/aws/en/ingestion/zerobus-ingest>; <https://docs.databricks.com/aws/en/ingestion/lakeflow-connect/zerobus-limits>; <https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/index.html>; <https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/file-detection-modes>; <https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/file-notification-mode>; <https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/copy-into/>; <https://docs.databricks.com/aws/en/ingestion/file-upload>; <https://docs.databricks.com/aws/ingestion/lakeflow-connect>; <https://docs.databricks.com/aws/en/ingestion/lakeflow-connect/workday-overview>; <https://docs.databricks.com/aws/en/ingestion/lakeflow-connect/mysql-overview>; <https://docs.databricks.com/aws/en/ingestion/lakeflow-connect/sql-server-overview>; <https://docs.databricks.com/aws/en/connect/streaming/kinesis>; <https://docs.databricks.com/aws/connect/unity-catalog/cloud-storage/external-locations>; <https://docs.databricks.com/aws/connect/storage/amazon-s3>; <https://docs.databricks.com/aws/connect/unity-catalog/cloud-storage/s3/s3-external-location-manual>; <https://docs.databricks.com/aws/en/connect/unity-catalog/managed-storage>; <https://docs.databricks.com/aws/connect/external-systems>; <https://docs.databricks.com/connect/unity-catalog/storage-credentials.html>; <https://docs.databricks.com/aws/en/connect/storage/tutorial-s3-instance-profile>; <https://docs.databricks.com/aws/en/connect/streaming/kafka-authentication>; <https://docs.databricks.com/aws/en/structured-streaming/kafka.html>.

- **Lakehouse Federation, OpenSharing and the Marketplace** (read 2026-10-16, for the comparison with SageMaker Unified Studio in [`DATABRICKS.md`](DATABRICKS.md)): <https://docs.databricks.com/aws/en/query-federation/>; <https://docs.databricks.com/query-federation/catalog-federation/>; <https://docs.databricks.com/aws/en/query-federation/database-federation>; <https://docs.databricks.com/aws/en/query-federation/hms-federation-concepts>; <https://docs.databricks.com/aws/query-federation/hms-federation-glue>; <https://docs.databricks.com/aws/en/query-federation/redshift>; <https://docs.databricks.com/aws/en/query-federation/jdbc>; <https://docs.databricks.com/aws/en/delta-sharing/>; <https://docs.databricks.com/aws/delta-sharing/recipient>; <https://docs.databricks.com/aws/delta-sharing/share-data-open>; <https://docs.databricks.com/en/marketplace/>.

- **Unity Catalog: the metastore, privileges, ABAC, governed tags, classification, lineage, system tables, external access and Discover** (read 2026-10-16, for the comparison with SageMaker Unified Studio in [`DATABRICKS.md`](DATABRICKS.md)): <https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-lineage.html>; <https://docs.databricks.com/aws/en/data-governance/unity-catalog/best-practices>; <https://docs.databricks.com/aws/en/data-governance/unity-catalog/enable-workspaces>; <https://docs.databricks.com/aws/en/data-governance/unity-catalog/create-metastore>; <https://docs.databricks.com/aws/en/data-governance/unity-catalog/access-control/privileges-reference>; <https://docs.databricks.com/aws/data-governance/unity-catalog>; <https://docs.databricks.com/aws/en/data-governance/unity-catalog/hive-metastore>; <https://docs.databricks.com/aws/en/data-governance/unity-catalog/access-control/>; <https://docs.databricks.com/aws/en/data-governance/unity-catalog/access-control/permissions-concepts>; <https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/privileges.html>; <https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac>; <https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/requirements>; <https://docs.databricks.com/aws/en/data-governance/unity-catalog/tags>; <https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-classification>; <https://docs.databricks.com/aws/en/data-governance/unity-catalog/external-lineage>; <https://docs.databricks.com/aws/en/data-governance/unity-catalog/hms-federation/>; <https://docs.databricks.com/aws/en/catalogs/binding>; <https://docs.databricks.com/aws/en/uc-semantics>; <https://docs.databricks.com/aws/en/uc-semantics/metric-views/>; <https://docs.databricks.com/aws/en/external-access/iceberg>; <https://docs.databricks.com/aws/en/external-access/integrations>; <https://docs.databricks.com/aws/en/external-access/compatibility-mode>; <https://docs.databricks.com/aws/en/discover/>; <https://docs.databricks.com/aws/en/catalog-explorer/>; <https://docs.databricks.com/aws/en/comments/ai-comments>.

- **AI/BI dashboards, Genie, Databricks SQL and the BI partners** (read 2026-10-16, for the comparison with SageMaker Unified Studio in [`DATABRICKS.md`](DATABRICKS.md)): <https://docs.databricks.com/aws/en/dashboards/>; <https://docs.databricks.com/aws/en/dashboards/tutorials/workspace-dashboard-api>; <https://docs.databricks.com/aws/en/dashboards/tutorials/create-dashboard>; <https://docs.databricks.com/aws/en/dashboards/manage/data-modeling/datasets>; <https://docs.databricks.com/aws/en/dashboards/limits>; <https://docs.databricks.com/aws/en/dashboards/parameters>; <https://docs.databricks.com/aws/en/dashboards/share>; <https://docs.databricks.com/aws/en/dashboards/tutorials/dashboard-crud-api>; <https://docs.databricks.com/aws/dashboards/admin>; <https://docs.databricks.com/aws/dashboards/schedule-subscribe>; <https://docs.databricks.com/aws/en/dashboards/share/embedding/>; <https://docs.databricks.com/aws/en/dashboards/genie-spaces>; <https://docs.databricks.com/aws/en/dashboards/automate>; <https://docs.databricks.com/aws/dashboards/clone-legacy-to-aibi>; <https://docs.databricks.com/aws/en/dashboards/tutorials>; <https://docs.databricks.com/aws/en/ai-bi/release-notes/2026>; <https://docs.databricks.com/aws/en/ai-bi/release-notes/2024>; <https://docs.databricks.com/aws/en/ai-bi/release-notes/>; <https://docs.databricks.com/aws/en/ai-bi/release-notes/2025>; <https://docs.databricks.com/aws/ai-bi/tools>; <https://docs.databricks.com/aws/en/genie-agents/>; <https://docs.databricks.com/aws/en/genie-agents/concepts>; <https://docs.databricks.com/aws/en/genie-ui/genie>; <https://docs.databricks.com/aws/en/sql/user/sql-editor/write-queries>; <https://docs.databricks.com/sql/get-started/concepts.html>; <https://docs.databricks.com/aws/en/sql/user/dashboards/>; <https://docs.databricks.com/aws/sql/language-manual/sql-ref-privileges>; <https://docs.databricks.com/aws/en/partner-connect/>; <https://docs.databricks.com/aws/en/partner-connect/ingestion>; <https://docs.databricks.com/en/partners/bi/power-bi.html>; <https://docs.databricks.com/aws/en/partners/ingestion/fivetran>; <https://docs.databricks.com/aws/en/partners/ingestion/>.

- **Generative AI: Foundation Model APIs, external models, Unity Gateway, the Playground, AI Functions, agents and AI Search** (read 2026-10-16, for the comparison with SageMaker Unified Studio in [`DATABRICKS.md`](DATABRICKS.md)): <https://docs.databricks.com/aws/en/agents/>; <https://docs.databricks.com/aws/en/agents/legacy/>; <https://docs.databricks.com/aws/en/agents/deploy>; <https://docs.databricks.com/aws/en/agents/deploy/agent-runtime>; <https://docs.databricks.com/aws/en/agents/query-llms>; <https://docs.databricks.com/aws/en/agents/concepts>; <https://docs.databricks.com/aws/en/agents/custom-agents/agent-bricks-cli>; <https://docs.databricks.com/aws/en/agents/custom-agents/author-agent>; <https://docs.databricks.com/aws/en/agents/mcp-tools/>; <https://docs.databricks.com/aws/en/agents/agent-bricks/knowledge-assistant>; <https://docs.databricks.com/aws/en/agents/agent-bricks/multi-agent-supervisor>; <https://docs.databricks.com/aws/en/agents/agent-bricks/custom-llm>; <https://docs.databricks.com/aws/en/agents/agent-bricks/info-extraction>; <https://docs.databricks.com/aws/en/agents/agent-bricks/key-info-extraction>; <https://docs.databricks.com/aws/en/ai-gateway/overview-serving-endpoints>; <https://docs.databricks.com/aws/en/ai-gateway/model-provider-services>; <https://docs.databricks.com/aws/en/ai-gateway/configure-ai-gateway-endpoints>; <https://docs.databricks.com/aws/en/ai-gateway/index/>; <https://docs.databricks.com/aws/en/ai-gateway/rate-limits>; <https://docs.databricks.com/aws/en/ai-gateway/configure-traffic-splitting>; <https://docs.databricks.com/aws/en/ai-gateway/usage-tracking>; <https://docs.databricks.com/aws/en/ai-gateway/inference-tables>; <https://docs.databricks.com/aws/en/ai-gateway/budgets>; <https://docs.databricks.com/aws/en/ai-gateway/model-services>; <https://docs.databricks.com/aws/en/ai-gateway/overview-beta>; <https://docs.databricks.com/aws/en/unity-gateway/model-region-availability>; <https://docs.databricks.com/aws/en/unity-gateway/concepts>; <https://docs.databricks.com/aws/en/large-language-models/foundation-model-training>; <https://docs.databricks.com/aws/en/large-language-models/ai-playground>; <https://docs.databricks.com/aws/large-language-models/ai-functions>; <https://docs.databricks.com/aws/en/large-language-models/batch-inference-pipelines>; <https://docs.databricks.com/aws/en/generative-ai/external-models>; <https://docs.databricks.com/aws/en/ai-search/ai-search>; <https://docs.databricks.com/aws/en/ai-search/cost-management>; <https://docs.databricks.com/aws/en/vector-search/create-vector-search>.

- **Machine learning: the ML Runtime, AutoML, Feature Store, MLflow, Model Serving and AI Runtime** (read 2026-10-16, for the comparison with SageMaker Unified Studio in [`DATABRICKS.md`](DATABRICKS.md)): <https://docs.databricks.com/aws/machine-learning/model-serving/>; <https://docs.databricks.com/machine-learning/foundation-models/>; <https://docs.databricks.com/aws/en/machine-learning/foundation-model-apis/priority-mode>; <https://docs.databricks.com/aws/en/machine-learning/foundation-model-apis/deploy-prov-throughput-foundation-model-apis>; <https://docs.databricks.com/aws/en/machine-learning/foundation-models/supported-models>; <https://docs.databricks.com/aws/en/machine-learning/model-serving/foundation-model-overview>; <https://docs.databricks.com/aws/en/machine-learning/foundation-models/external-models/>; <https://docs.databricks.com/aws/en/machine-learning/ai-runtime/overview>; <https://docs.databricks.com/aws/en/machine-learning/train-model>; <https://docs.databricks.com/aws/en/machine-learning/ai-runtime/guides>; <https://docs.databricks.com/aws/en/machine-learning/databricks-runtime-ml>; <https://docs.databricks.com/aws/machine-learning/automl/>; <https://docs.databricks.com/aws/en/machine-learning/feature-store/>; <https://docs.databricks.com/aws/en/machine-learning/manage-model-lifecycle/>; <https://docs.databricks.com/aws/en/machine-learning/model-serving/custom-models>; <https://docs.databricks.com/aws/en/machine-learning/model-serving/model-serving-limits>; <https://docs.databricks.com/aws/en/machine-learning/model-serving/model-serving-intro>; <https://docs.databricks.com/aws/machine-learning/mlops/mlops-workflow>; <https://docs.databricks.com/machine-learning/mlops/deployment-patterns/>; <https://docs.databricks.com/aws/en/machine-learning/mlops/mlops-stacks>; <https://docs.databricks.com/aws/en/machine-learning/mlops/ci-cd-for-ml>; <https://docs.databricks.com/aws/en/mlflow/>; <https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/>; <https://docs.databricks.com/aws/en/mlflow3/genai/agent-observability-and-quality>.

- **Lakebase** (read 2026-10-16, for the comparison with SageMaker Unified Studio in [`DATABRICKS.md`](DATABRICKS.md)): <https://docs.databricks.com/aws/en/oltp/about>; <https://docs.databricks.com/aws/en/oltp/>; <https://docs.databricks.com/aws/en/oltp/projects/about>; <https://docs.databricks.com/aws/en/oltp/projects/manage-projects>.

- **Security and networking: the deployment architectures, PrivateLink, IP access lists, serverless network policies, customer-managed keys and authentication** (read 2026-10-16, for the comparison with SageMaker Unified Studio in [`DATABRICKS.md`](DATABRICKS.md)): <https://docs.databricks.com/aws/en/security/network/classic>; <https://docs.databricks.com/aws/security/auth/entitlements>; <https://docs.databricks.com/aws/en/security/auth>; <https://docs.databricks.com/aws/en/security/network/deployment-architecture/>; <https://docs.databricks.com/aws/security/network/serverless-network-security>; <https://docs.databricks.com/aws/en/security/network/classic/customer-managed-vpc.html>; <https://docs.databricks.com/aws/security/keys/customer-managed-keys>; <https://docs.databricks.com/aws/en/security/network/deployment-architecture/managed-security>; <https://docs.databricks.com/aws/en/security/network/classic/privatelink>; <https://docs.databricks.com/aws/en/security/network>; <https://docs.databricks.com/aws/en/security/network/front-end/ip-access-list>; <https://docs.databricks.com/aws/en/security/network/serverless-network-security/network-policies>; <https://docs.databricks.com/aws/en/security/network/serverless-network-security/pl-aws-resources>; <https://docs.databricks.com/aws/en/security/privacy/enhanced-security-compliance>; <https://docs.databricks.com/aws/en/security/privacy/security-profile>; <https://docs.databricks.com/aws/en/security/privacy>.

- **Account and workspace administration, tiers and getting started** (read 2026-10-16, for the comparison with SageMaker Unified Studio in [`DATABRICKS.md`](DATABRICKS.md)): <https://docs.databricks.com/aws/en/admin/clusters/policy-definition>; <https://docs.databricks.com/aws/en/admin/workspace-settings/base-environment>; <https://docs.databricks.com/admin/clusters/policies>; <https://docs.databricks.com/aws/en/admin/clusters/policy-families>; <https://docs.databricks.com/aws/en/admin/sql/serverless>; <https://docs.databricks.com/en/admin/sql/warehouse-types.html>; <https://docs.databricks.com/aws/en/admin/system-tables/billing.html>; <https://docs.databricks.com/aws/en/admin/admin-concepts>; <https://docs.databricks.com/aws/en/admin/users-groups>; <https://docs.databricks.com/aws/en/admin/users-groups/scim/>; <https://docs.databricks.com/aws/admin/system-tables/billing>; <https://docs.databricks.com/aws/admin/account-settings/standard-tier>; <https://docs.databricks.com/aws/en/admin/workspace/serverless-workspaces>; <https://docs.databricks.com/aws/admin/sql/data-access-configuration>; <https://docs.databricks.com/aws/en/admin/system-tables>; <https://docs.databricks.com/aws/en/workspace/navigate-workspace>; <https://docs.databricks.com/en/workspace/unified-nav.html>; <https://docs.databricks.com/aws/en/workspace/databricks-one>; <https://docs.databricks.com/aws/en/getting-started/free-edition>; <https://docs.databricks.com/aws/en/getting-started/free-trial-vs-free-edition>; <https://docs.databricks.com/aws/en/getting-started/free-edition-limitations>; <https://docs.databricks.com/aws/getting-started/community-edition-limitations>; <https://docs.databricks.com/aws/getting-started/concepts>; <https://docs.databricks.com/aws/en/getting-started/high-level-architecture>; <https://docs.databricks.com/aws/getting-started/overview>; <https://docs.databricks.com/aws/en/resources/feature-region-support>.

- **Archived, GCP and localized copies of pages** (read 2026-10-16, for the comparison with SageMaker Unified Studio in [`DATABRICKS.md`](DATABRICKS.md)): <https://docs.databricks.com/aws/en/archive/connectors/jdbc>; <https://docs.databricks.com/aws/archive/admin-guide/assume-role>; <https://docs.databricks.com/aws/en/archive/legacy/external-access-iceberg>; <https://docs.databricks.com/gcp/dev-tools/databricks-connect/cluster-config>; <https://docs.databricks.com/gcp/en/dev-tools/databricks-connect/python/limitations>; <https://docs.databricks.com/gcp/en/genie-one/>; <https://docs.databricks.com/gcp/compute/serverless/dependencies>; <https://docs.databricks.com/gcp/en/workspace/databricks-one>; <https://docs.databricks.com/gcp/en/release-notes/runtime/18lts>; <https://docs.databricks.com/gcp/en/admin/system-tables/billing>; <https://docs.databricks.com/gcp/en/developers/best-practices>; <https://docs.databricks.com/aws/ja/release-notes/product/2026/june>; <https://docs.databricks.com/aws/pt/release-notes/product/2025/december>; <https://docs.databricks.com/data/metastores/aws-glue-metastore.html>.

- **Databricks product, pricing, press and developer pages, and the Unity Catalog project** (read 2026-10-16, for the comparison with SageMaker Unified Studio in [`DATABRICKS.md`](DATABRICKS.md)): <https://databricks.com/blog/next-generation-databricks-notebooks-simple-and-powerful>; <https://www.databricks.com/it/blog/announcing-pycharm-integration-databricks>; <https://www.databricks.com/company/newsroom/press-releases/databricks-unveils-lakeflow-designer-data-analysts-build-reliable>; <https://www.databricks.com/product/pricing/jobs>; <https://developers.databricks.com/docs/lakehouse/jobs.md>; <https://answers.databricks.com/delta-live-tables-evolution-spark-declarative-pipelines>; <https://www.databricks.com/company/newsroom/press-releases/databricks-donates-declarative-pipelines-apache-sparktm-open-source>; <https://www.databricks.com/blog/announcing-lakeflow-designer-no-code-etl>; <https://www.databricks.com/product/pricing/databricks-sql>; <https://www.databricks.com/product/business-intelligence/databricks-one>; <https://www.databricks.com/blog/announcing-public-preview-databricks-one>; <https://www.databricks.com/product/pricing>; <https://answers.databricks.com/does-serverless-pricing-work>; <https://www.databricks.com/product/pricing/datascience-ml>; <https://www.databricks.com/product/pricing/product-pricing/instance-types?57336c35_page=6>; <https://developers.databricks.com/docs/unity-gateway/overview>; <https://developers.databricks.com/docs/agents/overview.md>; <https://www.databricks.com/company/newsroom/press-releases/databricks-launches-agent-bricks-new-approach-building-ai-agents>; <https://www.databricks.com/blog/introducing-databricks-assistant-data-science-agent>; <https://www.databricks.com/blog/introducing-databricks-one>; <https://www.databricks.com/en/blog/announcing-public-preview-databricks-one>; <https://www.databricks.com/br/training/catalog/automated-deployment-with-declarative-automation-bundles-portuguese-br-3915>; <https://www.databricks.com/product/unity-catalog>; <https://www.databricks.com/product/aws-pricing>; <https://www.databricks.com/company/newsroom>; <https://www.databricks.com/product/pricing/platform-addons>; <https://www.databricks.com/product/data-engineering/lakeflow-connect/zerobus-ingest>; <https://www.databricks.com/product/marketplace>; <https://www.databricks.com/company/newsroom/press-releases/databricks-open-sources-unity-catalog-creating-industrys-only-open>; <https://www.unitycatalog.io/>.

- **Databricks community and knowledge-base articles, the Azure copies of pages the AWS docs lack, and third-party pages (JetBrains, the Airflow provider, dbt, the Terraform provider, InfoQ, Medium)** (read 2026-10-16, for the comparison with SageMaker Unified Studio in [`DATABRICKS.md`](DATABRICKS.md)): <https://learn.microsoft.com/en-us/Azure/databricks/ai-bi/release-notes/2026>; <https://kb.databricks.com/clusters/azure-ssh-cluster-driver-node>; <https://community.databricks.com/t5/community-articles/beyond-notebooks-why-ssh-access-to-the-databricks-driver-matters/td-p/146540>; <https://blog.jetbrains.com/pycharm/2024/08/introducing-the-pycharm-databricks-integration/>; <https://plugins.jetbrains.com/plugin/24359-databricks>; <https://community.databricks.com/t5/community-articles/databricks-free-edition-the-announcement-from-data-ai-summit/m-p/129013>; <https://community.databricks.com/t5/announcements/psa-community-edition-retires-on-january-1-2026-move-to-the-free/td-p/141888>; <https://learn.microsoft.com/en-us/azure/databricks/dev-tools/databricks-connect/python/jupyterlab>; <https://medium.com/databricks-community/databricks-genie-code-signals-a-bigger-shift-6dab0f752bb7>; <https://learn.microsoft.com/en-us/azure/databricks/release-notes/runtime/18lts>; <https://community.databricks.com/t5/databricks-university-alliance/announcing-databricks-free-edition/m-p/125692>; <https://airflow.apache.org/docs/apache-airflow-providers-databricks/7.4.0/operators/workflow.html>; <https://www.infoq.com/news/2025/07/databricks-declarative-pipelines>; <https://cloud.getdbt.com>; <https://registry.terraform.io/providers/databricks/databricks/latest/docs/resources/dashboard>; <https://azure.microsoft.com/en-us/pricing/details/databricks/>; <https://kb.databricks.com/unity-catalog/iam-role-access-denied-on-cross-account-s3-buckets-in-unity-catalog>; <https://community.databricks.com/t5/data-engineering/compatibility-mode-for-aws-redshift/td-p/168495>.

- **AWS on reading Databricks tables through Glue's catalog federation, and Databricks reading Glue Iceberg tables** (read 2026-10-16, for the comparison with SageMaker Unified Studio in [`DATABRICKS.md`](DATABRICKS.md)): <https://aws.amazon.com/about-aws/whats-new/2025/11/aws-glue-catalog-federation-remote-apache-iceberg-catalogs>; <https://aws.amazon.com/blogs/big-data/introducing-catalog-federation-for-apache-iceberg-tables-in-the-aws-glue-data-catalog/>; <https://aws.amazon.com/blogs/big-data/access-databricks-unity-catalog-data-using-catalog-federation-in-the-aws-glue-data-catalog/>; <https://aws.amazon.com/blogs/big-data/access-amazon-s3-iceberg-tables-from-databricks-using-aws-glue-iceberg-rest-catalog-in-amazon-sagemaker-lakehouse>.

## Books

A reading list added at the user's request, not authorities. None of these has been read against this
design; none is cited by a decision, a stage or an invariant; where a book and a measurement disagree
the measurement wins (Lesson 30). The rejected titles are recorded so the same search is not run
twice. Kindle availability was checked 2026-08-29.

- **AWS Certified Advanced Networking Study Guide: Specialty (ANS-C01), 2nd ed.** — Todd Montgomery
  (Sybex/Wiley, 2023), Kindle:
  <https://www.amazon.com/Certified-Advanced-Networking-Study-Guide-ebook/dp/B0CJZZ9BK5>. The broadest
  single-volume coverage of the layer this project builds on — VPC, subnets against AZs, route tables,
  security groups against NACLs, gateway *and* interface endpoints, PrivateLink, Transit Gateway,
  peering, Route 53 including Resolver and private hosted zones. An exam book, thin on *why*; the most
  recent one that covers everything `docs/NETWORK.md` describes.

- **AWS Advanced Networking Exam Guide: ANS-C01** — Kam Agahian et al. (independently published, 2022),
  Kindle: <https://www.amazon.com/AWS-Advanced-Networking-Exam-Guide-ebook/dp/B0BC6T8FKR>. Written by
  career network engineers (several CCIE/CCDE contributors): reference architectures and topology
  reasoning rather than exam recall. A complement to the Sybex, and older.

- **AWS Networking Fundamentals: A Practical Guide to Understand How to Build a Virtual Datacenter into
  the AWS Cloud** — Toni Pasanen (independently published, 2021), Kindle:
  <https://www.amazon.com/AWS-Networking-Fundamentals-Understand-Datacenter-ebook/dp/B09PKMWSQ7>, also
  on Leanpub: <https://leanpub.com/aws-networking-fundamentals>. The practical one: it builds a virtual
  datacenter piece by piece and follows a packet through it, the mental model the two egress paths and
  the VPN host's NAT role need. Self-published and unedited — reviews report wrong figure captions, so
  read the diagrams against the text.

- **AWS Cookbook: Recipes for Success on AWS** — John Culkin and Mike Zazon (O'Reilly, 2021), Kindle:
  <https://www.amazon.com/AWS-Cookbook-John-Culkin-ebook/dp/B09N5P9BXJ>; publisher:
  <https://www.oreilly.com/library/view/aws-cookbook/9781492092599/>. Short runnable recipes; the
  networking chapter covers endpoints, peering and Transit Gateway. Ageing — treat a recipe as a shape,
  not as current syntax.

- **Amazon Web Services in Action, 3rd ed.** — Andreas and Michael Wittig (Manning, 2023), Kindle:
  <https://www.amazon.com/Amazon-Services-Action-Third-depth-ebook/dp/B0C1ZYCMPV>; publisher:
  <https://www.manning.com/books/amazon-web-services-in-action-third-edition>. Not a networking book,
  but its VPC chapter is the best didactic first pass — the register `CLAUDE.md`'s "Expertise" section
  asks for.

- **Mastering AWS Security, 2nd ed.** — Laurent Mathieu (Packt, 2024):
  <https://www.packtpub.com/en-us/product/mastering-aws-security-9781805125440>. Network isolation, IAM,
  KMS, data protection. The nearest published treatment of what this project calls the perimeter; it
  does not reach the SCP/RCP construction the data-perimeter whitepaper above carries.

Rejected: *Practical AWS Networking* (Mitesh Soni, Packt 2017) and *AWS Networking Cookbook* (Das and
Modi, Packt 2017) predate Transit Gateway and most of PrivateLink — the titles match what one would
search for, and the content does not. A crop of 2025 Kindle titles with generic names (*AWS Certified
Advanced Networking – Specialty 2025*; *Mastering AWS VPC*) are self-published with no editorial track
record; check the sample before buying.
