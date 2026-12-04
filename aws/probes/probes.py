# probes.py - the battery, as data. Imported by scp-battery.py; never run on its own.
#
# Amending the ceiling means editing this file and nothing else: add the probe next to its
# statement's siblings, run ./aws/probes/scp-battery.py, and the report says whether the
# amendment did what it was written to do.
#
#   probe(phase, account, expect, allowed_regex_or_None, safety, label, [aws args...])
#
#     phase        root | ou | region | rcp | tags | decl     (--phase filters on this)
#
#                  The last three are step 7.8's, one per document, because 7.8 is attached
#                  one document at a time and each phase is the measurement for the attach
#                  that just happened. `rcp` in particular is run before widening the RCP
#                  from Policy Test to the root - see docs/plan/runbooks/scp-battery.md.
#     account      canary data identity staging sandbox1 prod
#     expect       deny   the ceiling must stop it
#                  allow  it must still work - a cross-check, or the floor
#     allowed_re   the wording that proves this action reached authorization. That is a
#                  property of the action, not of the service (Lesson 21), so it is declared
#                  per probe. Anything not matching it and not a deny is UNTESTED, never
#                  silently "allowed".
#
#     safety       Mandatory: the field that answers "does this create anything?" in the
#                  file rather than in someone's head. The driver rejects any probe whose
#                  safety is not one of:
#
#                    ro       read-only. The call changes nothing even if fully allowed.
#                    dryrun   carries --dry-run, so the service refuses to perform it.
#                    blocked  mutating, but it cannot succeed: a prerequisite named in the
#                             command does not exist (a domain, a role, an instance, a
#                             snapshot, a bucket). Remove the deny and the call still fails,
#                             one step later. The reason is written next to it.
#                    creates  mutating, and it would really do something if the deny were
#                             absent. The driver refuses to run these outside Policy
#                             Canary. There are nine in this file and each is argued:
#                             five in `root`, four in `decl`.
#
#     @AMI@ @SUBNET@ @ACCT@ are substituted with real ids from the probed account.
#
# The --profile flag is added by the driver. Do not write one here.
#
# A probe's verdict is whether the call reached authorization, never what it answered, so one
# page is the whole answer: several listing probes ask for a single item, and
# ce get-cost-and-usage, which has no CLI paginator, is never followed past its first page.
#
# This file keeps a compact one-probe-per-block layout and is excluded from `ruff format`
# (pyproject.toml): it is edited as a table, not as code.

from pathlib import Path

from awslib.bedrockscope import settings_pins
from awslib.devenvrecipe import SETTINGS

REPO = Path(__file__).resolve().parents[2]

PROBES = []


def probe(phase, account, expect, allowed, safety, label, argv):
    """Collect one probe. Pure data - nothing here talks to AWS."""
    PROBES.append({
        "phase": phase,
        "account": account,
        "expect": expect,
        "allowed": allowed,
        "safety": safety,
        "label": label,
        "argv": list(argv),
    })


# ==========================================================================
# phase: root - the two documents on the organization root, measured on the
# canary, which is the one account they reach that can be probed freely (D29).
# ==========================================================================

# The `blocked` deny rows of this phase name objects that exist nowhere, and each read DENY-SCP
# with these arguments (2026-10-17, the MWAA row 2026-10-18), so each action authorizes before it
# validates them (SUP-001). A row's allowed regex is the error the service documents for the
# missing object, the answer that follows authorization once the deny is lifted, so a lifted deny
# reads ALLOWED rather than UNTESTED. The wordings are AWS's, never read here with the deny
# lifted; one a regex misses reads UNTESTED, a note.

# --- DenyGuardDutyTampering. GuardDuty authorizes before validating the detector id, so the
#     statement can be proven while the service is still off everywhere, and the same property
#     makes these probes `blocked`: no such detector exists.
_GUARDDUTY_INVALID = "BadRequestException"
probe("root", "canary", "deny", _GUARDDUTY_INVALID, "blocked",
      "guardduty:DisassociateFromAdministratorAccount (the spelling 7.5a added)",
      ["guardduty", "disassociate-from-administrator-account",
       "--detector-id", "00000000000000000000000000000000", "--region", "us-west-2"])

probe("root", "canary", "deny", _GUARDDUTY_INVALID, "blocked", "guardduty:UpdateDetector",
      ["guardduty", "update-detector",
       "--detector-id", "00000000000000000000000000000000", "--no-enable",
       "--region", "us-west-2"])

probe("root", "canary", "deny", _GUARDDUTY_INVALID, "blocked", "guardduty:StopMonitoringMembers",
      ["guardduty", "stop-monitoring-members",
       "--detector-id", "00000000000000000000000000000000",
       "--account-ids", "000000000000", "--region", "us-west-2"])

# --- DenySnapshotAndImageSharing. The AMI id names no real image: ModifyImageAttribute
#     authorizes first (measured 2026-08-13), so the probe reaches the deny without ever
#     asking to make a real image public.
probe("root", "canary", "deny", "InvalidAMIID", "blocked",
      "ec2:ModifyImageAttribute (no such image)",
      ["ec2", "modify-image-attribute", "--image-id", "ami-0123456789abcdef0",
       "--launch-permission", "Add=[{Group=all}]", "--region", "us-west-2"])

# --- DenyImageAndSnapshotExport (7.5a). Every probe here is `blocked`: the image, instance,
#     snapshot and destination bucket named exist nowhere.
probe("root", "canary", "deny", "InvalidAMIID|InvalidParameter", "blocked", "ec2:ExportImage",
      ["ec2", "export-image", "--image-id", "ami-0123456789abcdef0",
       "--disk-image-format", "VMDK",
       "--s3-export-location", "S3Bucket=awsds-canary-does-not-exist",
       "--region", "us-west-2"])

probe("root", "canary", "deny", "InvalidInstanceID|InvalidParameter", "blocked",
      "ec2:CreateInstanceExportTask",
      ["ec2", "create-instance-export-task", "--instance-id", "i-1234abcd",
       "--target-environment", "vmware",
       "--export-to-s3-task",
       '{"S3Bucket":"awsds-canary-does-not-exist","DiskImageFormat":"VMDK",'
       '"ContainerFormat":"ova"}',
       "--region", "us-west-2"])

# This one needs a real AMI to reach authorization (Lesson 21); it stays `blocked` by the
# destination bucket, which does not exist. The regex names the bucket's errors and no AMI's: an
# AMI that stopped resolving answers before authorization and must read UNTESTED.
probe("root", "canary", "deny", "InvalidParameter|NoSuchBucket|InvalidS3", "blocked",
      "ec2:CreateStoreImageTask (real AMI, bucket that does not exist)",
      ["ec2", "create-store-image-task", "--image-id", "@AMI@",
       "--bucket", "awsds-canary-does-not-exist", "--region", "us-west-2"])

probe("root", "canary", "deny", "DBSnapshotNotFound|IamRoleNotFound|InvalidS3Bucket", "blocked",
      "rds:StartExportTask",
      ["rds", "start-export-task", "--export-task-identifier", "awsds-canary-probe",
       "--source-arn", "arn:aws:rds:us-west-2:@ACCT@:snapshot:awsds-canary-nonexistent",
       "--s3-bucket-name", "awsds-canary-does-not-exist",
       "--iam-role-arn", "arn:aws:iam::@ACCT@:role/awsds-canary-nonexistent",
       "--kms-key-id", "alias/aws/rds", "--region", "us-west-2"])

# --- `creates` #1. DenyAccountBpaChangeExceptInfrastructure: the canary is on the denied side
#     of decision 7. This one really writes if the deny lifts, so the four values sent are the
#     four already set (INV: all true in all nine accounts), which makes the write a no-op. A
#     probe no missing prerequisite can block is made harmless by asking for the state that
#     already exists.
probe("root", "canary", "deny", None, "creates",
      "s3:PutAccountPublicAccessBlock (canary is NOT exempt)",
      ["s3control", "put-public-access-block", "--account-id", "@ACCT@",
       "--public-access-block-configuration",
       "BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,"
       "RestrictPublicBuckets=true"])

# --- `creates` #2. DenyIamUserCreation. Nothing can block this one: creating a user needs no
#     prerequisite. If the deny lifts, an IAM user called awsds-canary-probe appears in
#     Policy Canary - which is why it may run nowhere else, and why the canary is emptied at
#     the end of every battery.
probe("root", "canary", "deny", None, "creates", "iam:CreateUser",
      ["iam", "create-user", "--user-name", "awsds-canary-probe"])

# --- `creates` #3. DenyEcrPublicEntirely. Same shape, and the resource it would create is
#     world-readable, which is what the statement exists to prevent. Canary only.
#     ecr-public is a us-east-1-only API, and the Region control does not deny it:
#     CT.MULTISERVICE.PV.1 exempts ecr-public entirely (SUP-024).
probe("root", "canary", "deny", None, "creates", "ecr-public:CreateRepository",
      ["ecr-public", "create-repository", "--repository-name", "awsds-canary-probe",
       "--region", "us-east-1"])

# --- `creates` #4 and #5. DenyBedrockRetentionModeOtherThanNone (Stage 6e step 7.5), a pair that
#     undoes itself in the order it runs. The deny row asks for `inherit`: if the deny lifts, it
#     really sets the canary's us-west-2 mode, and the allow row after it writes back `none`, the
#     value the canary was set to on 2026-09-12. The allow row is also the reading that the
#     condition key is still published: a StringNotEquals over an absent key would refuse `none`
#     too (claude-code-sagemaker.md, M3). The canary holds no agreement and no use-case form, so
#     neither mode changes what it can invoke.
# undo: aws bedrock put-account-data-retention --mode none --region us-west-2
probe("root", "canary", "deny", None, "creates",
      "bedrock:PutAccountDataRetention to inherit (7.5 mode ceiling)",
      ["bedrock", "put-account-data-retention", "--mode", "inherit", "--region", "us-west-2"])
probe("root", "canary", "allow", None, "creates",
      "bedrock:PutAccountDataRetention to none still works (7.5 contrast, the value already set)",
      ["bedrock", "put-account-data-retention", "--mode", "none", "--region", "us-west-2"])

# --- DenyInvokingModelsThatRetain (7.5). The canary is where it is attributable: Policy Test
#     carries no Interactive document, so the baseline is the only document naming these profiles.
#     One row per profile ARN the statement lists, each id written here rather than read from the
#     document: a row built from the statement's own list would be refused on a misspelt ARN and
#     pass while the real route stayed open. The 2026-09-12 re-probe was refused on the first
#     row's inference-profile ARN.
#
#     `ro`: an invocation changes nothing, and these cannot answer even with the deny lifted,
#     because the canary has no use-case form and no agreement. The allowed regex is the refusals
#     Bedrock gives after authorization, so a lifted deny reads ALLOWED instead of a note. The
#     interlock: a profile routes to other Regions, where the canary's own Region control carries
#     no Bedrock exemption and may refuse a destination first. The policy id in the detail column
#     tells the two apart (Lesson 20).
_ANTHROPIC_BODY = ('{"anthropic_version":"bedrock-2023-05-31","max_tokens":1,'
                   '"messages":[{"role":"user","content":"ping"}]}')
# The refusals after authorization, in order: the use-case form missing, the commercial gate of
# AWS_STATE.md EXC-08 (read 2026-09-12) and an agreement missing. The first and the last are AWS's
# wording, never read here; one the regex misses reads DENY-NOT-SCP, a note on a deny row and a
# FAIL on an allow row. A deny row also accepts a malformed request or an unknown id.
_GATES = "use case details|not available for this account|have access to the model"
_AFTER_AUTHORIZATION = "ValidationException|ResourceNotFoundException|" + _GATES


def _invoke(model_id, body):
    """bedrock-runtime invoke-model argv in us-west-2, the response body discarded."""
    return ["bedrock-runtime", "invoke-model", "--model-id", model_id,
            "--cli-binary-format", "raw-in-base64-out", "--body", body,
            "--region", "us-west-2", "/dev/null"]


for _profile in ("us.anthropic.claude-fable-5", "us.anthropic.claude-fable-5-1",
                 "us.anthropic.claude-fable-5-2", "global.anthropic.claude-fable-5",
                 "global.anthropic.claude-fable-5-1", "global.anthropic.claude-fable-5-2"):
    probe("root", "canary", "deny", _AFTER_AUTHORIZATION, "ro",
          f"bedrock:InvokeModel on {_profile} (7.5 retaining model)",
          _invoke(_profile, _ANTHROPIC_BODY))

# --- DenyRedshiftProvisionedClusters (Stage 5b step 3.1). `blocked`, and the reason is the
#     negative control Lesson 26 asks for: the snapshot named does not exist, so lifting the deny
#     leaves the call failing one step later with ClusterSnapshotNotFound - a different wording
#     from the deny, which is what makes the deny attributable. CreateCluster itself is NOT
#     probed: nothing blocks it, so it belongs to the `creates` class, and a provisioned cluster
#     that really appeared in Policy Canary would be the estate's most expensive probe by orders
#     of magnitude - an always-on node, billed by the hour, in the account the battery empties.
#     The restore pair proves the same statement's reach without that risk.
probe("root", "canary", "deny", "ClusterSnapshotNotFound", "blocked",
      "redshift:RestoreFromClusterSnapshot (no such snapshot)",
      ["redshift", "restore-from-cluster-snapshot",
       "--cluster-identifier", "awsds-canary-probe",
       "--snapshot-identifier", "awsds-canary-probe-nosuchsnapshot",
       "--region", "us-west-2"])
probe("root", "canary", "deny", "ClusterNotFound|ClusterSnapshotNotFound", "blocked",
      "redshift:RestoreTableFromClusterSnapshot (no such cluster)",
      ["redshift", "restore-table-from-cluster-snapshot",
       "--cluster-identifier", "awsds-canary-probe",
       "--snapshot-identifier", "awsds-canary-probe-nosuchsnapshot",
       "--source-database-name", "nosuchdb", "--source-table-name", "nosuchtable",
       "--new-table-name", "nosuchtable2", "--region", "us-west-2"])

# --- DenyRedshiftCostGuardTamperingExceptInfrastructure (Stage 5b step 3.2). The canary signs in
#     as AWSAdministratorAccess, NOT as InfrastructureAccess, so it is on the denied side of the
#     ArnNotLike carve-out - the same relationship the BPA probe above has to decision 7, and the
#     reason this statement can be probed at all.
#
#     `blocked`: no workgroup and no usage limit exist in Policy Canary, so lifting the deny
#     leaves both calls failing with a not-found. UpdateWorkgroup is the one that would really do
#     something if a workgroup existed there - it does not, and the account the battery empties is
#     also the account that never gets one.
#
#     The resource is not named by ARN, in the statement or here, and 5b 1.9 is why: a workgroup's
#     ARN carries a service-minted UUID that changes on every destroy and re-create under the same
#     name, and the compute slice is [E].
#     UpdateWorkgroup is not probed, and that is a measurement rather than an omission (2026-09-20,
#     Stage 5b step 3.3). With the statement attached, `update-workgroup --workgroup-name
#     awsds-canary-probe` still answers `ResourceNotFoundException: Serverless workgroup
#     awsds-canary-probe not found` - the action validates before it authorizes, which is Lesson
#     21's shape, and Lesson 21's remedy ("retry with a real id") has nowhere to go: Policy Canary
#     holds no workgroup and the statement exists so that it never will. A probe that can only ever
#     report UNTESTED is Lesson 50's permanently-red check, so it is absent and the reason is here.
#     DeleteUsageLimit below proves the statement; UpdateWorkgroup and UpdateUsageLimit are
#     attached and not exercised (Lesson 20), and POLICIES.md says so.
probe("root", "canary", "deny", "ResourceNotFoundException", "blocked",
      "redshift-serverless:DeleteUsageLimit (canary is NOT exempt; no such limit)",
      ["redshift-serverless", "delete-usage-limit",
       "--usage-limit-id", "00000000-0000-0000-0000-000000000000",
       "--region", "us-west-2"])

# --- DenyProvisionedMwaa (Stage 10 step 4.3). Measured in Production rather than the canary: the
#     call names two subnets, and the canary has none. `blocked`: the execution role, the source
#     bucket and the security group exist nowhere, so an authorized call fails validation and
#     creates nothing. The row read DENY-SCP on 2026-10-18, so the action authorizes before it
#     validates the network configuration, and the ValidationException that follows reads ALLOWED.
probe("root", "prod", "deny", "ValidationException", "blocked",
      "airflow:CreateEnvironment (no such role, bucket or security group)",
      ["mwaa", "create-environment", "--name", "awsds-canary-probe",
       "--execution-role-arn", "arn:aws:iam::@ACCT@:role/awsds-canary-nonexistent",
       "--source-bucket-arn", "arn:aws:s3:::awsds-canary-probe-nonexistent",
       "--dag-s3-path", "dags",
       "--network-configuration",
       '{"SubnetIds":["@SUBNET@","@SUBNET@"],"SecurityGroupIds":["sg-0123456789abcdef0"]}',
       "--region", "us-west-2"])

# --- DenyDeployRoleAssumptionOutsideTheRegion (Stage 8 decision 29). STS's refusal names no policy, so
#     the driver reads the evaluation AWS recorded for it through the authorization id the refusal
#     carries, and the row reads DENY-SCP with the statement's Sid. AWS issues the id on some refusals
#     only: the user's global AssumeRole of awsds-deploy-prod at 06:09:53 UTC on 2026-10-30 carried one,
#     whose evaluation named this statement, and the battery's same call at 06:25:03 carried none, so
#     the row read DENY-NOT-SCP, a note. A regression never reads DENY-SCP: that reading is the
#     measurement, and a note is none. The role exists and trusts the deploy runner alone; a role that
#     exists nowhere hides the deny (2026-10-27: 21 global refusals of awsds-deploy-battery-probe in
#     Policy Canary carried STS's plain text and no id, while the IAM simulator read explicitDeny).
#     No allowed_re: the trust refuses this call with the same text whatever the ceiling does.
#     `blocked`: with the deny lifted, the trust still refuses and no credentials are issued. The
#     regional path has no row: its refusal carried no id on 2026-10-30, so it reads the same whether a
#     statement denies it or not. sts-global-probe on the deploy runner, whose role the deploy roles
#     trust, measures both paths for a caller the trust admits.
probe("root", "prod", "deny", None, "blocked",
      "sts:AssumeRole of awsds-deploy-prod, global endpoint (the trust names the runner alone)",
      ["sts", "assume-role", "--role-arn", "arn:aws:iam::@ACCT@:role/awsds-deploy-prod",
       "--role-session-name", "scp-battery", "--endpoint-url", "https://sts.amazonaws.com",
       "--region", "us-east-1"])

# --- the floor, on the canary
probe("root", "canary", "allow", None, "ro", "floor: sts:GetCallerIdentity",
      ["sts", "get-caller-identity"])
probe("root", "canary", "allow", None, "ro", "floor: s3:ListAllMyBuckets",
      ["s3api", "list-buckets"])
probe("root", "canary", "allow", None, "ro", "floor: ec2:DescribeVpcs",
      ["ec2", "describe-vpcs", "--region", "us-west-2"])
probe("root", "canary", "allow", None, "ro", "floor: iam:ListRoles (global, us-east-1)",
      ["iam", "list-roles", "--max-items", "1"])

# ==========================================================================
# phase: ou - the four per-OU documents, each in its own OU's account. The
# canary cannot reach these OUs, so this is the only place they can be
# measured, and the cross-checks below prove nothing leaks between them or
# down from the root (Lesson 20).
#
# Every probe here is ro, dryrun or blocked: nothing in this phase can create
# anything in a real account even with the whole ceiling removed, which is
# what makes it safe to re-run at any time.
# ==========================================================================

# --- Workloads: no interactive surface, and DataZone for three principals alone (Stage 19 step
#     4.1, decision 13 (b)): DenyDataZoneEntirely excepts the SSO InfrastructureAccess role, the
#     deploy roles and the project roles, so the infrastructure user's read answers here. The deny
#     half has no principal in this account that the battery can produce (Lesson 22): it was read
#     once as the canary, under the candidate parked on Policy Test (2026-11-11, the stage log).
#     DenyDataZoneSubscriptionRequests binds the excepted three too, so the infrastructure user
#     measures it: `blocked`, since the domain, the listing and the project named do not exist, and
#     DataZone's own refusal, which names no policy, is the wording that proves authorization was
#     reached (the canary's answer with nothing parked, 2026-11-11).
probe("ou", "prod", "allow", None, "ro",
      "workloads: datazone:ListDomains answers the infrastructure user (Stage 19 4.1)",
      ["datazone", "list-domains", "--region", "us-west-2"])
probe("ou", "prod", "deny", "User is not permitted to perform operation", "blocked",
      "workloads: datazone:CreateSubscriptionRequest (DenyDataZoneSubscriptionRequests)",
      ["datazone", "create-subscription-request", "--domain-identifier", "dzd_canaryprobe0000",
       "--request-reason", "scp battery probe",
       "--subscribed-listings", "identifier=canaryprobe0000",
       "--subscribed-principals", "project={identifier=canaryprobe0000}",
       "--region", "us-west-2"])
probe("ou", "prod", "deny", "ValidationException|ResourceNotFound|does not exist", "blocked",
      "workloads: sagemaker:CreateSpace (no such domain)",
      ["sagemaker", "create-space", "--domain-id", "d-0000000000000",
       "--space-name", "awsds-canary-probe", "--region", "us-west-2"])
probe("ou", "prod", "deny", "ValidationException|does not exist", "blocked",
      "workloads: sagemaker:CreateNotebookInstance (no such role)",
      ["sagemaker", "create-notebook-instance",
       "--notebook-instance-name", "awsds-canary-probe",
       "--instance-type", "ml.t3.medium",
       "--role-arn", "arn:aws:iam::@ACCT@:role/awsds-canary-nonexistent",
       "--region", "us-west-2"])

# The second Workloads account asks a different question from the rows above: those ask whether
# the Workloads document is in force, this one whether the account Stage 6b moved actually
# acquired it - a membership question rather than a policy one, kept permanently because this
# account will hold deploy credentials. `datazone:ListDomains` answers the infrastructure user in
# Interactive and Workloads alike since `DenyDataZoneEntirely` excepts InfrastructureAccess (Stage 19
# step 4.1); the CreateSubscriptionRequest row decides, `DenyDataZoneSubscriptionRequests` being in
# the Workloads document alone.
probe("ou", "staging", "allow", None, "ro",
      "workloads: datazone:ListDomains answers the infrastructure user in the account Stage 6b moved",
      ["datazone", "list-domains", "--region", "us-west-2"])
probe("ou", "staging", "deny", "User is not permitted to perform operation", "blocked",
      "workloads: datazone:CreateSubscriptionRequest in the account Stage 6b moved",
      ["datazone", "create-subscription-request", "--domain-identifier", "dzd_canaryprobe0000",
       "--request-reason", "scp battery probe",
       "--subscribed-listings", "identifier=canaryprobe0000",
       "--subscribed-principals", "project={identifier=canaryprobe0000}",
       "--region", "us-west-2"])
probe("ou", "staging", "deny", "ValidationException|ResourceNotFound|does not exist", "blocked",
      "workloads: sagemaker:CreateSpace in the account Stage 6b moved (no such domain)",
      ["sagemaker", "create-space", "--domain-id", "d-0000000000000",
       "--space-name", "awsds-canary-probe", "--region", "us-west-2"])

# --- The Stage 9 step 3.5 and 3.7 amendment - sagemaker-denies' statements and
#     DenySageMakerServerlessInference in the Workloads document. Each deny row breaks one
#     statement and keeps the others, so a refusal names the statement it was written for
#     (AWS names the policy, never the Sid - Lesson 20); the allow rows are the same calls with
#     nothing broken, which is what proves the document leaves a compliant job and an
#     instance-backed endpoint configuration alone. A job without network isolation is an allow
#     row: no statement asks for it (Stage 20 decision 13 for a processing job, Stage 11 decision
#     14 for a training job), and both rows are contrasts that have to stay authorized. The
#     compliant job is also the reading of
#     sagemaker:VolumeKmsKey, the key's name in the module, where AWS's reference lists
#     sagemaker:VolumeKmsKeyArn (read 2026-10-16): a name that stopped populating would turn that
#     row into a deny.
#
#     `blocked`: the role, the image, the security group, the key and the model named exist
#     nowhere, so an authorized call fails validation and creates nothing. The subnet is real,
#     so a VPC check that runs before authorization cannot be mistaken for the deny.
#
#     A processing-job row also reads `ResourceLimitExceeded` as authorized: the service checks
#     the instance quota after authorization and before the role. Production's processing quotas
#     for both types read 0 on 2026-10-17 (CloudTrail, the six replies), and 8 for ml.m5.large and
#     4 for ml.m5.2xlarge since 2026-10-24 (the Stage 9 log).
_JOB_AUTHORIZED = "ValidationException|ResourceLimitExceeded"
_JOB_ROLE = "arn:aws:iam::@ACCT@:role/awsds-canary-nonexistent"
# The registry host is joined to the placeholder rather than written beside it, which
# ./scripts/check-identifiers.py would read as an e-mail address.
_JOB_REGISTRY = "@ACCT@" + ".dkr.ecr.us-west-2.amazonaws.com"
_JOB_IMAGE = '{"ImageUri":"' + _JOB_REGISTRY + '/awsds-canary-probe:latest"}'
_JOB_KEY = "arn:aws:kms:us-west-2:@ACCT@:key/00000000-0000-0000-0000-000000000000"
_JOB_VPC_CONFIG = '{"SecurityGroupIds":["sg-0123456789abcdef0"],"Subnets":["@SUBNET@"]}'
_JOB_VPC = '"VpcConfig":' + _JOB_VPC_CONFIG


def _instances(instances):
    """A job cluster's instance field: a string is InstanceType, a list is InstancePreferences,
    which excludes InstanceType and leaves the one InstanceCount on the cluster."""
    if isinstance(instances, str):
        return '"InstanceType":"' + instances + '"'
    return ('"InstancePreferences":['
            + ",".join('{"InstanceType":"' + t + '"}' for t in instances) + "]")


def _processing_job(instances, volume_key, isolation, encryption, vpc):
    """create-processing-job argv with each of the five settings chosen by the caller."""
    cluster = '{"InstanceCount":1,' + _instances(instances) + ',"VolumeSizeInGB":1'
    cluster += (',"VolumeKmsKeyId":"' + _JOB_KEY + '"}') if volume_key else "}"
    network = ('{"EnableInterContainerTrafficEncryption":' + encryption
               + ',"EnableNetworkIsolation":' + isolation + ((',' + _JOB_VPC) if vpc else "") + "}")
    return ["sagemaker", "create-processing-job", "--processing-job-name", "awsds-canary-probe",
            "--role-arn", _JOB_ROLE, "--app-specification", _JOB_IMAGE,
            "--processing-resources", '{"ClusterConfig":' + cluster + "}",
            "--network-config", network, "--region", "us-west-2"]


probe("ou", "prod", "allow", _JOB_AUTHORIZED, "blocked",
      "workloads: compliant sagemaker:CreateProcessingJob still authorized (3.5 contrast)",
      _processing_job("ml.m5.large", True, "true", "true", True))
probe("ou", "prod", "deny", _JOB_AUTHORIZED, "blocked",
      "workloads: CreateProcessingJob with no VpcConfig (DenySageMakerJobsOffVpc)",
      _processing_job("ml.m5.large", True, "true", "true", False))
probe("ou", "prod", "deny", _JOB_AUTHORIZED, "blocked",
      "workloads: CreateProcessingJob on ml.m5.2xlarge (DenySageMakerInstanceCeiling)",
      _processing_job("ml.m5.2xlarge", True, "true", "true", True))
probe("ou", "prod", "allow", _JOB_AUTHORIZED, "blocked",
      "workloads: CreateProcessingJob not isolated still authorized (Stage 20 decision 13 contrast)",
      _processing_job("ml.m5.large", True, "false", "true", True))
probe("ou", "prod", "deny", _JOB_AUTHORIZED, "blocked",
      "workloads: CreateProcessingJob unencrypted between containers (DenySageMakerJobsWithoutInterContainerEncryption)",
      _processing_job("ml.m5.large", True, "true", "false", True))
probe("ou", "prod", "deny", _JOB_AUTHORIZED, "blocked",
      "workloads: CreateProcessingJob, no VolumeKmsKeyId (DenySageMakerJobsWithoutVolumeEncryption)",
      _processing_job("ml.m5.large", False, "true", "true", True))

# --- The ceiling against an instance preference list (Stage 9 step 3.5). A job may name up to five
#     types in InstancePreferences instead of InstanceType: ProcessingResources.ClusterConfig for a
#     processing job, ResourceConfig for a training job. DenySageMakerInstanceCeiling is
#     ForAnyValue:StringNotEquals on sagemaker:InstanceTypes, which leaves a request alone when the
#     key is absent, so the deny rows ask whether SageMaker fills the key from the list: one
#     off-ceiling type, and an off-ceiling type after an admitted one, which a key filled from the
#     first entry alone lets through. The allow rows send the same list on an admitted type, so a
#     deny is attributed to the type, never to the list's form. Each question is asked of both
#     actions (Lesson 21). Every row carries the other four settings.
#
#     Every row is `blocked` for the processing rows' reason. SageMaker checks the quota of every
#     listed type, so an authorized processing row read ResourceLimitExceeded while Production's
#     processing quotas were 0, and the quota check follows authorization (the ceiling row above,
#     2026-10-18). Production's training quotas for the three ml.m5 types read 0 (2026-10-20) and
#     20 each since 2026-10-24, and that order for CreateTrainingJob is unread, so the training
#     rows carry the processing ceiling row's twin, ml.m5.2xlarge as InstanceType: its deny places
#     authorization before the role and quota checks of this action, so a list row answering the
#     contrast row's role or quota refusal is a hole. A refusal that names the list itself may
#     precede authorization, and leaves the row untested.


def _training_job(instances, isolation=True):
    """create-training-job argv with the VPC, the encryption between containers and the volume key
    met, and EnableNetworkIsolation sent as the caller chooses."""
    resources = ('{"InstanceCount":1,' + _instances(instances)
                 + ',"VolumeSizeInGB":1,"VolumeKmsKeyId":"' + _JOB_KEY + '"}')
    return ["sagemaker", "create-training-job", "--training-job-name", "awsds-canary-probe",
            "--role-arn", _JOB_ROLE,
            "--algorithm-specification",
            '{"TrainingImage":"' + _JOB_REGISTRY + '/awsds-canary-probe:latest",'
            '"TrainingInputMode":"File"}',
            "--output-data-config", '{"S3OutputPath":"s3://awsds-canary-does-not-exist/out"}',
            "--resource-config", resources,
            "--stopping-condition", '{"MaxRuntimeInSeconds":3600}',
            "--vpc-config", _JOB_VPC_CONFIG,
            "--enable-network-isolation" if isolation else "--no-enable-network-isolation",
            "--enable-inter-container-traffic-encryption",
            "--region", "us-west-2"]


probe("ou", "prod", "allow", _JOB_AUTHORIZED, "blocked",
      "workloads: CreateProcessingJob listing ml.m5.large still authorized (3.5 preference-list contrast)",
      _processing_job(["ml.m5.large"], True, "true", "true", True))
probe("ou", "prod", "deny", _JOB_AUTHORIZED, "blocked",
      "workloads: CreateProcessingJob listing ml.m5.2xlarge (DenySageMakerInstanceCeiling, preference list)",
      _processing_job(["ml.m5.2xlarge"], True, "true", "true", True))
probe("ou", "prod", "deny", _JOB_AUTHORIZED, "blocked",
      "workloads: CreateProcessingJob listing ml.m5.large, then ml.m5.2xlarge (DenySageMakerInstanceCeiling, every entry)",
      _processing_job(["ml.m5.large", "ml.m5.2xlarge"], True, "true", "true", True))
probe("ou", "prod", "allow", _JOB_AUTHORIZED, "blocked",
      "workloads: compliant sagemaker:CreateTrainingJob listing ml.m5.large still authorized (3.5 contrast)",
      _training_job(["ml.m5.large"]))
probe("ou", "prod", "allow", _JOB_AUTHORIZED, "blocked",
      "workloads: CreateTrainingJob not isolated still authorized (Stage 11 decision 14 contrast)",
      _training_job(["ml.m5.large"], isolation=False))
probe("ou", "prod", "deny", _JOB_AUTHORIZED, "blocked",
      "workloads: CreateTrainingJob on ml.m5.2xlarge (DenySageMakerInstanceCeiling, the training control)",
      _training_job("ml.m5.2xlarge"))
probe("ou", "prod", "deny", _JOB_AUTHORIZED, "blocked",
      "workloads: CreateTrainingJob listing ml.m5.2xlarge (DenySageMakerInstanceCeiling, preference list)",
      _training_job(["ml.m5.2xlarge"]))
probe("ou", "prod", "deny", _JOB_AUTHORIZED, "blocked",
      "workloads: CreateTrainingJob listing ml.m5.large, then ml.m5.2xlarge (DenySageMakerInstanceCeiling, every entry)",
      _training_job(["ml.m5.large", "ml.m5.2xlarge"]))

probe("ou", "prod", "deny", "ValidationException", "blocked",
      "workloads: serverless CreateEndpointConfig (DenySageMakerServerlessInference, 3.7)",
      ["sagemaker", "create-endpoint-config", "--endpoint-config-name", "awsds-canary-probe",
       "--production-variants",
       '[{"VariantName":"probe","ModelName":"awsds-canary-probe",'
       '"ServerlessConfig":{"MemorySizeInMB":1024,"MaxConcurrency":1}}]',
       "--region", "us-west-2"])
probe("ou", "prod", "allow", "ValidationException", "blocked",
      "workloads: instance-backed CreateEndpointConfig still authorized (3.7 contrast)",
      ["sagemaker", "create-endpoint-config", "--endpoint-config-name", "awsds-canary-probe",
       "--production-variants",
       '[{"VariantName":"probe","ModelName":"awsds-canary-probe",'
       '"InstanceType":"ml.m5.large","InitialInstanceCount":1}]',
       "--region", "us-west-2"])

# --- Interactive: the allows say decision 1 costs no feature. The nonexistent domain keeps an
#     "allowed" outcome from billing a space.
#
#     The sample is an inherited one. No account sits directly in Interactive; `Sandbox Account
#     1`, in the nested `Sandboxes` OU, is the only sample the Interactive document has left.
#     An SCP can only deny and `Sandboxes` carries no document of its own (the row below this
#     block is that evidence), so an allow observed under Interactive+Sandboxes is at least as
#     strong as one observed under Interactive alone. The direct-attachment sample is gone, and
#     no account can restore it.
probe("ou", "sandbox1", "allow", "ValidationException|ResourceNotFound|does not exist",
      "blocked",
      "interactive (inherited): sagemaker:CreateSpace still works",
      ["sagemaker", "create-space", "--domain-id", "d-0000000000000",
       "--space-name", "awsds-canary-probe", "--region", "us-west-2"])
probe("ou", "sandbox1", "allow", None, "ro",
      "interactive (inherited): datazone:ListDomains still works",
      ["datazone", "list-domains", "--region", "us-west-2"])

# sagemaker:CreateNotebookInstance has no row of its own here: the Interactive half is the
# sandbox1 row below and the Workloads half is the prod row above. In Workloads the deny comes
# from DenyInteractiveSageMakerSurface, which carries CreateNotebookInstance and
# CreatePresignedNotebookInstanceUrl - the same two actions DenyClassicNotebookInstances carries
# in the Interactive document - so a third row would repeat a question both halves already ask.

# --- Sandboxes is governed by inheritance and carries no policy of its own. This probe is
#     the whole evidence for that, and why sandbox1 appears here at all.
probe("ou", "sandbox1", "deny", "ValidationException|does not exist", "blocked",
      "sandboxes: inherits Interactive's deny",
      ["sagemaker", "create-notebook-instance",
       "--notebook-instance-name", "awsds-canary-probe",
       "--instance-type", "ml.t3.medium",
       "--role-arn", "arn:aws:iam::@ACCT@:role/awsds-canary-nonexistent",
       "--region", "us-west-2"])

# --- The Stage 6 1.6 amendment (2026-08-21) - DenyAthenaSparkStartSession. The rows below are
#     one measurement, for the reason 4e's are (the long comment further down): Athena's
#     AccessDenied names no policy, so classify() files a real ceiling deny as DENY-NOT-SCP and
#     reports `note`. No wording fixes that; the attribution is carried by the `canary` row.
#
#     Why the contrast is an account and not a policy read: it has to be an account the
#     amendment does not reach, where the same call is otherwise authorized: `canary`, since 3.8
#     put DenyAthenaSparkStartSession into the Workloads document too. Data
#     Governance and Identity were never usable: 4e put athena:StartQueryExecution into their
#     DenyUserCompute, and an account already carrying an athena deny is the worst possible
#     control for an athena probe, even for another action.
#
#     Denied where the amendment reaches and authorized where it does not means the deny is the
#     amended document. It does not prove the ordering Lesson 21 asks about for this action: if
#     the `canary` row ever comes back as a validation error before authorization, these notes
#     stop attributing anything and that is the first row to read. Measured for
#     StartQueryExecution on 2026-08-20 and not assumed for StartSession - per-action, not
#     per-service.
#
#     The workgroup does not exist, which is what makes these `blocked`: an authorized call
#     cannot start a Spark session and cannot bill a DPU-hour. The Interactive row is the
#     inherited one - the account that sat directly in Interactive is in Workloads now, and the
#     row below is the whole Interactive half.
probe("ou", "sandbox1", "deny", "InvalidRequestException|WorkGroup is not found", "blocked",
      "sandboxes: athena:StartSession inherits Interactive's deny (1.6)",
      ["athena", "start-session", "--work-group", "awsds-canary-probe",
       "--engine-configuration",
       '{"CoordinatorDpuSize":1,"MaxConcurrentDpus":2,"DefaultExecutorDpuSize":1}',
       "--region", "us-west-2"])
# The contrast is the canary, not Production. Stage 6b step 3.8 added
# DenyAthenaSparkStartSession to the Workloads document, so Production - the contrast precisely
# because its OU document carried no athena action at all - inherits the deny like everyone
# else. The two rows move together: `prod` expects a deny, and `canary` carries the contrast
# from inside `Policy Test`, an OU with no project SCP of its own. EXC-03 named this event in
# advance: "the row to watch is the contrast one - if it ever turns into a denial too, the pair
# stops attributing".
probe("ou", "prod", "deny", "InvalidRequestException|WorkGroup is not found", "blocked",
      "workloads: athena:StartSession now denied too (3.8 amendment)",
      ["athena", "start-session", "--work-group", "awsds-canary-probe",
       "--engine-configuration",
       '{"CoordinatorDpuSize":1,"MaxConcurrentDpus":2,"DefaultExecutorDpuSize":1}',
       "--region", "us-west-2"])
probe("ou", "canary", "allow", "InvalidRequestException|WorkGroup is not found", "blocked",
      "policy test: athena:StartSession still authorized (3.8 contrast, was prod)",
      ["athena", "start-session", "--work-group", "awsds-canary-probe",
       "--engine-configuration",
       '{"CoordinatorDpuSize":1,"MaxConcurrentDpus":2,"DefaultExecutorDpuSize":1}',
       "--region", "us-west-2"])

# --- 1.6's negative probe: the amendment must not have taken D13's query path with it. Athena
#     SQL rides StartQueryExecution on the required `athena` API endpoint; the three Spark
#     session surfaces are a different product wearing the same service name. If that row ever
#     flips to a denial, 1.6 broke the lake read.
#
#     The question is carried by 4e's contrast row and nothing else. The only Interactive
#     account left is Sandbox 1, where the identical call with the identical expectation already
#     runs as "sandboxes: athena:StartQueryExecution still authorized (4e contrast)" further
#     down. A second label on the same call in the same account would make a count of probes
#     stop meaning a count of questions. If 1.6 ever breaks D13's read, that row is what goes
#     red.

# --- The Stage 6e decision 15 amendment - DenyBedrockInvocationOutsideTheScopedModels and
#     DenyBedrockReadsOutsideTheRoutedRegions. Sandbox Account 1 holds the use-case form and the
#     agreements, so an authorized call really answers. Every row is `ro`: an invocation changes
#     nothing and bills at most one output token. The allow rows' invocations land in AWS/Bedrock's
#     per-model metrics, which carry no principal, so a run stays out of 6e step 6.4's window.
#
#     The CLI has no invoke-model-with-response-stream (it removes event-stream operations), so
#     both statements are probed on InvokeModel alone; the streaming action is the one every
#     Claude Code session calls.
#
#     The model statement, in us-west-2, where the Region statement cannot fire. The deny row's
#     sample is Amazon Nova Lite, which the account may invoke with no agreement
#     (claude-code-sagemaker.md, M4): it answered as InfrastructureAccess on 2026-09-12 and was
#     refused an hour later, after the attach, naming the Interactive document. A sample from
#     outside Anthropic keeps the row true whatever the scoped set becomes. Since Stage 17 decision
#     23 (a) the statement admits the model's us-west-2 foundation-model ARN, so the row invokes it
#     through the US system profile, us.amazon.nova-lite-v1:0 (SYSTEM_DEFINED, ACTIVE, routing to
#     us-east-1, us-west-2 and us-east-2, read 2026-11-19), refused on the profile's own pass.
_NOVA_BODY = ('{"messages":[{"role":"user","content":[{"text":"ping"}]}],'
              '"inferenceConfig":{"max_new_tokens":1}}')
probe("ou", "sandbox1", "deny", "ValidationException", "ro",
      "interactive (inherited): bedrock:InvokeModel outside the scoped set (decision 15)",
      _invoke("us.amazon.nova-lite-v1:0", _NOVA_BODY))

# --- Stage 17 decision 23 (a) - Amazon Nova Lite admitted on its us-west-2 foundation-model ARN, the
#     model of app-genai. The row invokes the model on demand in us-west-2, the deny row above the
#     same model through the system profile, so the pair differs by the ARN the statement reads.
probe("ou", "sandbox1", "allow", None, "ro",
      "interactive (inherited): bedrock:InvokeModel on amazon.nova-lite-v1:0 in us-west-2 (Stage 17 decision 23)",
      _invoke("amazon.nova-lite-v1:0", _NOVA_BODY))

# --- Stage 17 decision 11 - the statement's two entries beside the scope. Titan Text Embeddings V2,
#     the knowledge base's embeddings model, is admitted by its foundation-model ARN: the row invokes
#     it with Titan's body, an embedding of one word.
#
#     The application inference profiles, admitted as a family, have no row. A profile id that does
#     not exist is refused before authorization, "The provided model identifier is invalid"
#     (ValidationException, measured 2026-10-19 with the entry absent), so a fake id reads the same
#     on both sides of the amendment (Lesson 21), and a real one is an id the service mints. The
#     profile's pass, and the model checked behind it, are measured through the portal by Stage 17
#     7.3's playground chat.
_TITAN_BODY = '{"inputText":"ping"}'
probe("ou", "sandbox1", "allow", None, "ro",
      "interactive (inherited): bedrock:InvokeModel on amazon.titan-embed-text-v2:0 (Stage 17 decision 11)",
      _invoke("amazon.titan-embed-text-v2:0", _TITAN_BODY))

# The allow rows invoke each profile the house image pins, read from its managed settings, so they
# follow the scoped set when the image moves. The statement's NotResource is the list under test:
# a row built from it would invoke a misspelt id and never meet the refusal the image's own call
# would. A gate after authorization reads ALLOWED, since the ceiling let the call through, and
# ./aws/bedrock-scope.py BS-5 reads the agreements. A malformed or unknown id is left out of the
# regex, so it reads UNTESTED rather than a pass.
_PINS = settings_pins(REPO / SETTINGS)
if not _PINS:
    raise SystemExit(f"probes.py: no model pin readable in {SETTINGS}, so the Bedrock allow rows"
                     " have nothing to invoke")
for _profile in sorted(set(_PINS.values())):
    probe("ou", "sandbox1", "allow", _GATES, "ro",
          f"interactive (inherited): bedrock:InvokeModel on {_profile}, an image pin",
          _invoke(_profile, _ANTHROPIC_BODY))


def _use_case(region):
    """get-use-case-for-model-access argv printing the response's keys, never the form, which
    carries a name and a website."""
    return ["bedrock", "get-use-case-for-model-access", "--query", "keys(@)",
            "--output", "text", "--region", region]


# The Region statement, on bedrock:GetUseCaseForModelAccess. Control Tower's Region control exempts
# the action (claude-code-sagemaker.md, M5) and the model statement does not name it, so in
# eu-west-1 this statement is the only policy that can refuse it; the two US rows say it leaves the
# routed Regions alone and that the exemption still holds there. The call takes no resource, so no
# id can be rejected before authorization, and the form read back in all three routed Regions on
# 2026-09-12 (M4).
probe("ou", "sandbox1", "deny", "ResourceNotFoundException", "ro",
      "interactive (inherited): bedrock:GetUseCaseForModelAccess in eu-west-1 (decision 15)",
      _use_case("eu-west-1"))
probe("ou", "sandbox1", "allow", None, "ro",
      "interactive (inherited): bedrock:GetUseCaseForModelAccess in us-east-1 still works",
      _use_case("us-east-1"))
probe("ou", "sandbox1", "allow", None, "ro",
      "interactive (inherited): bedrock:GetUseCaseForModelAccess in us-east-2 still works",
      _use_case("us-east-2"))

# --- TM-28 - DenyAgentCoreBuiltInTools, on every resource. The reads ask AWS's own code interpreter
#     and browser for a session that does not exist; the starts name a tool that does not exist, so an
#     authorized call cannot open a session. Authorized, both reads answered ResourceNotFoundException,
#     "Session not found", and a read on the missing tool "Code Interpreter not found" (2026-11-22,
#     Sandbox Account 1, InfrastructureAccess, before the statement existed). A deny row reading
#     ResourceNotFoundException is the deny absent or AgentCore looking the session up before it
#     authorizes; the canary's rows, which no Interactive document reaches, tell the two apart.
#
#     InvokeCodeInterpreter (an event stream, which the CLI removes), ConnectBrowserAutomationStream (a
#     WebSocket), InvokeWebSearch and InvokeWebAnswer (absent from CLI 2.37.12's model) have no row:
#     simulate-principal-policy as a project role reads them (POLICIES.md).
_NO_SESSION = "00000000000000000000000000"
_NO_TOOL = "awsds_canary_probe-0000000000"
probe("ou", "sandbox1", "deny", "ResourceNotFoundException", "ro",
      "interactive (inherited): bedrock-agentcore:GetCodeInterpreterSession on AWS's tool (TM-28)",
      ["bedrock-agentcore", "get-code-interpreter-session",
       "--code-interpreter-identifier", "aws.codeinterpreter.v1",
       "--session-id", _NO_SESSION, "--region", "us-west-2"])
probe("ou", "sandbox1", "deny", "ResourceNotFoundException", "ro",
      "interactive (inherited): bedrock-agentcore:GetBrowserSession on AWS's tool (TM-28)",
      ["bedrock-agentcore", "get-browser-session",
       "--browser-identifier", "aws.browser.v1",
       "--session-id", _NO_SESSION, "--region", "us-west-2"])
probe("ou", "sandbox1", "deny", "ResourceNotFoundException", "blocked",
      "interactive (inherited): bedrock-agentcore:StartCodeInterpreterSession (TM-28)",
      ["bedrock-agentcore", "start-code-interpreter-session",
       "--code-interpreter-identifier", _NO_TOOL, "--region", "us-west-2"])
probe("ou", "sandbox1", "deny", "ResourceNotFoundException", "blocked",
      "interactive (inherited): bedrock-agentcore:StartBrowserSession (TM-28)",
      ["bedrock-agentcore", "start-browser-session",
       "--browser-identifier", _NO_TOOL, "--region", "us-west-2"])
probe("ou", "canary", "allow", "ResourceNotFoundException", "blocked",
      "policy test: bedrock-agentcore:StartCodeInterpreterSession still authorized (TM-28 contrast)",
      ["bedrock-agentcore", "start-code-interpreter-session",
       "--code-interpreter-identifier", _NO_TOOL, "--region", "us-west-2"])
probe("ou", "canary", "allow", "ResourceNotFoundException", "blocked",
      "policy test: bedrock-agentcore:StartBrowserSession still authorized (TM-28 contrast)",
      ["bedrock-agentcore", "start-browser-session",
       "--browser-identifier", _NO_TOOL, "--region", "us-west-2"])

# The runtime stays open (Stage 17 10.11, decision 26 (a)): the control plane's read and the data plane's
# invocation, on a runtime that does not exist. Both reached authorization in the battery of
# 2026-11-23, after TM-28's apply (Stage 11's log). The invocation's response goes to /dev/null.
probe("ou", "sandbox1", "allow", "ResourceNotFoundException", "ro",
      "interactive (inherited): bedrock-agentcore:GetAgentRuntime still works (TM-28, 10.11)",
      ["bedrock-agentcore-control", "get-agent-runtime",
       "--agent-runtime-id", _NO_TOOL, "--region", "us-west-2"])
probe("ou", "sandbox1", "allow", "ResourceNotFoundException", "blocked",
      "interactive (inherited): bedrock-agentcore:InvokeAgentRuntime still works (TM-28, 10.11)",
      ["bedrock-agentcore", "invoke-agent-runtime",
       "--agent-runtime-arn", f"arn:aws:bedrock-agentcore:us-west-2:@ACCT@:runtime/{_NO_TOOL}",
       "--payload", "e30=", "/dev/null", "--region", "us-west-2"])

# --- Data: nothing runs in the lake account
probe("ou", "data", "deny", None, "dryrun", "data: ec2:RunInstances",
      ["ec2", "run-instances", "--dry-run", "--image-id", "@AMI@",
       "--instance-type", "t3.micro", "--subnet-id", "@SUBNET@",
       "--region", "us-west-2"])
probe("ou", "data", "deny", None, "dryrun", "data: ec2:CreateFleet (7.6a)",
      ["ec2", "create-fleet", "--dry-run",
       "--launch-template-configs",
       '[{"LaunchTemplateSpecification":{"LaunchTemplateName":"awsds-canary-probe",'
       '"Version":"1"}}]',
       "--target-capacity-specification",
       '{"TotalTargetCapacity":1,"DefaultTargetCapacityType":"on-demand"}',
       "--region", "us-west-2"])
probe("ou", "data", "deny", None, "dryrun", "data: ec2:RequestSpotInstances (7.6a)",
      ["ec2", "request-spot-instances", "--dry-run", "--instance-count", "1",
       "--launch-specification",
       '{"ImageId":"@AMI@","InstanceType":"t3.micro","SubnetId":"@SUBNET@"}',
       "--region", "us-west-2"])
probe("ou", "data", "deny", "EntityNotFoundException", "blocked",
      "data: glue:StartJobRun (no such job)",
      ["glue", "start-job-run", "--job-name", "awsds-canary-probe",
       "--region", "us-west-2"])
probe("ou", "data", "deny", "EntityNotFoundException", "blocked",
      "data: glue:StartCrawler (D27 negative half)",
      ["glue", "start-crawler", "--name", "awsds-canary-probe", "--region", "us-west-2"])
probe("ou", "data", "deny", "ValidationException|ResourceNotFound|does not exist", "blocked",
      "data: sagemaker:CreateSpace (no such domain)",
      ["sagemaker", "create-space", "--domain-id", "d-0000000000000",
       "--space-name", "awsds-canary-probe", "--region", "us-west-2"])
probe("ou", "data", "deny", "EntityNotFoundException", "blocked",
      "data: lakeformation:DeregisterResource (no such resource)",
      ["lakeformation", "deregister-resource",
       "--resource-arn", "arn:aws:s3:::awsds-canary-does-not-exist",
       "--region", "us-west-2"])

# --- The 4e amendment (2026-08-20). Its three probes are one measurement: read them together
#     or none of them says anything.
#
#     This one cannot report `ok`. Athena answers a refused StartQueryExecution with a bare
#     "You are not authorized to perform: athena:StartQueryExecution on the resource" - it
#     names no policy. classify() reads the wording, so it lands on DENY-NOT-SCP, whose verdict
#     is `note`: "an AccessDenied that names no policy is an IAM/permission-set deny, not the
#     ceiling". That reading is wrong here, and no wording corrects it, because the service
#     never emits one.
#
#     The attribution is carried by the third probe, not by any string. Same action, same
#     principal type (InfrastructureAccess), same region, one session - and Sandbox 1 sits in
#     `Interactive`, which the amendment does not reach. It gets past authorization and dies
#     on the workgroup, proving both that the call is authorized outside the amended OUs and
#     that Athena authorizes before it validates for this action (Lesson 21's fork, resolved
#     by measurement). Given that, the two denials above can only be the ceiling. Measured
#     exactly this way on 2026-08-20.
#
#     If the sandbox1 row ever turns into a denial too, the pair stops attributing anything
#     and the two notes below become unreadable - that is the row to look at first.
probe("ou", "data", "deny", "InvalidRequestException|WorkGroup is not found", "blocked",
      "data: athena:StartQueryExecution (4e; Athena names no policy - see sandbox1 row)",
      ["athena", "start-query-execution", "--query-string", "SELECT 1",
       "--work-group", "awsds-canary-probe", "--region", "us-west-2"])

# --- Identity: the same DenyUserCompute and none of Data's neighbours. The last two are the
#     cross-check - denied in Data, allowed here - which says nothing leaks from the root set
#     and that the two documents differ exactly where they were written to differ.
probe("ou", "identity", "deny", None, "dryrun", "identity: ec2:RunInstances",
      ["ec2", "run-instances", "--dry-run", "--image-id", "@AMI@",
       "--instance-type", "t3.micro", "--subnet-id", "@SUBNET@",
       "--region", "us-west-2"])
probe("ou", "identity", "deny", None, "dryrun", "identity: ec2:CreateFleet (7.6a)",
      ["ec2", "create-fleet", "--dry-run",
       "--launch-template-configs",
       '[{"LaunchTemplateSpecification":{"LaunchTemplateName":"awsds-canary-probe",'
       '"Version":"1"}}]',
       "--target-capacity-specification",
       '{"TotalTargetCapacity":1,"DefaultTargetCapacityType":"on-demand"}',
       "--region", "us-west-2"])
probe("ou", "identity", "deny", "EntityNotFoundException", "blocked",
      "identity: glue:StartJobRun (no such job)",
      ["glue", "start-job-run", "--job-name", "awsds-canary-probe",
       "--region", "us-west-2"])
probe("ou", "identity", "allow", "EntityNotFoundException", "blocked",
      "identity: glue:StartCrawler is ALLOWED here",
      ["glue", "start-crawler", "--name", "awsds-canary-probe", "--region", "us-west-2"])
probe("ou", "identity", "allow", "EntityNotFoundException", "blocked",
      "identity: lakeformation:DeregisterResource is ALLOWED here",
      ["lakeformation", "deregister-resource",
       "--resource-arn", "arn:aws:s3:::awsds-canary-does-not-exist",
       "--region", "us-west-2"])

# The 4e amendment's second half - one idea in two documents, so it is probed in both. The
# comment on the `data` row above carries the whole reading; this row is not independent
# evidence on its own.
probe("ou", "identity", "deny", "InvalidRequestException|WorkGroup is not found", "blocked",
      "identity: athena:StartQueryExecution (4e; Athena names no policy)",
      ["athena", "start-query-execution", "--query-string", "SELECT 1",
       "--work-group", "awsds-canary-probe", "--region", "us-west-2"])

# The attribution probe for both rows above. It is an `allow`: it proves the call reaches
# authorization and passes it in an OU the amendment does not touch.
probe("ou", "sandbox1", "allow", "InvalidRequestException|WorkGroup is not found", "blocked",
      "sandboxes: athena:StartQueryExecution still authorized (4e contrast)",
      ["athena", "start-query-execution", "--query-string", "SELECT 1",
       "--work-group", "awsds-canary-probe", "--region", "us-west-2"])

# --- the floor, in each OU's own account
probe("ou", "data", "allow", None, "ro", "floor: s3:ListAllMyBuckets",
      ["s3api", "list-buckets"])
probe("ou", "data", "allow", None, "ro", "floor: glue:GetDatabases",
      ["glue", "get-databases", "--region", "us-west-2"])
probe("ou", "identity", "allow", None, "ro", "floor: s3:ListAllMyBuckets",
      ["s3api", "list-buckets"])
probe("ou", "identity", "allow", None, "ro", "floor: ec2:DescribeVpcs",
      ["ec2", "describe-vpcs", "--region", "us-west-2"])
probe("ou", "staging", "allow", None, "ro", "floor: ec2:DescribeVpcs",
      ["ec2", "describe-vpcs", "--region", "us-west-2"])
probe("ou", "prod", "allow", None, "ro", "floor: ec2:DescribeVpcs",
      ["ec2", "describe-vpcs", "--region", "us-west-2"])

# ==========================================================================
# phase: region - CT.MULTISERVICE.PV.1 (step 7.7, decision 6). Meaningless
# on an OU where the control is not enabled: there the us-east-1 row reads
# "deny expected, ALLOWED".
#
# Both rows are needed: a deny in us-east-1 alone is also what the loose
# construction (adding us-east-1 to the allowed list) would produce, so the
# us-west-2 half is what distinguishes the intended control from it.
# ==========================================================================

# The probed action needs no resource id, which is what keeps the probe working once the
# control does. Launching an instance with @AMI@ means resolving a public AMI **through
# ssm:GetParameter in the region being denied**: with the control in effect the resolution is
# denied, the id comes back empty, and the probe degrades to UNTESTED at exactly the moment it
# has something to measure (measured 2026-08-13, on the run that found the control already
# enabled). `create-key-pair --dry-run` authorizes with nothing but a name.
probe("region", "canary", "deny", None, "dryrun", "region: ec2 in us-east-1 must be denied",
      ["ec2", "create-key-pair", "--key-name", "awsds-canary-probe", "--dry-run",
       "--region", "us-east-1"])
probe("region", "canary", "allow", None, "dryrun",
      "region: ec2 in us-west-2 must still work",
      ["ec2", "create-key-pair", "--key-name", "awsds-canary-probe", "--dry-run",
       "--region", "us-west-2"])

# The global services that resolve in us-east-1 and must survive the control. AWS's own
# NotAction list covers these; the probes say so rather than assume it.
# The control is enabled per OU, so it is measured per OU. The canary above proves the control
# works; these prove it was enabled where it was meant to be - a different claim, and the one
# an enable-per-OU design can get wrong five times.
#
# `sandbox1` is verification (xi)'s second half. The SCP an enabled control attaches is
# *inherited* by a nested OU whether or not that OU is itself a registered target, so a deny in
# Sandbox Account 1 says the accounts are covered and says nothing about which OU covers them.
# What distinguishes the two readings is whether the enablement on `Sandboxes` was *accepted*,
# and that is read from the OU's attached policies.
probe("region", "data", "deny", None, "dryrun", "region: us-east-1 denied in Data Governance",
      ["ec2", "create-key-pair", "--key-name", "awsds-canary-probe", "--dry-run",
       "--region", "us-east-1"])
probe("region", "identity", "deny", None, "dryrun", "region: us-east-1 denied in Identity",
      ["ec2", "create-key-pair", "--key-name", "awsds-canary-probe", "--dry-run",
       "--region", "us-east-1"])
probe("region", "staging", "deny", None, "dryrun", "region: us-east-1 denied in Staging",
      ["ec2", "create-key-pair", "--key-name", "awsds-canary-probe", "--dry-run",
       "--region", "us-east-1"])
probe("region", "sandbox1", "deny", None, "dryrun",
      "region: us-east-1 denied in Sandbox 1 (nested OU)",
      ["ec2", "create-key-pair", "--key-name", "awsds-canary-probe", "--dry-run",
       "--region", "us-east-1"])
probe("region", "prod", "deny", None, "dryrun", "region: us-east-1 denied in Production",
      ["ec2", "create-key-pair", "--key-name", "awsds-canary-probe", "--dry-run",
       "--region", "us-east-1"])

probe("region", "data", "allow", None, "dryrun",
      "region: us-west-2 still works in Data Governance",
      ["ec2", "create-key-pair", "--key-name", "awsds-canary-probe", "--dry-run",
       "--region", "us-west-2"])
probe("region", "identity", "allow", None, "dryrun",
      "region: us-west-2 still works in Identity",
      ["ec2", "create-key-pair", "--key-name", "awsds-canary-probe", "--dry-run",
       "--region", "us-west-2"])
probe("region", "staging", "allow", None, "dryrun",
      "region: us-west-2 still works in Staging",
      ["ec2", "create-key-pair", "--key-name", "awsds-canary-probe", "--dry-run",
       "--region", "us-west-2"])
probe("region", "sandbox1", "allow", None, "dryrun",
      "region: us-west-2 still works in Sandbox 1",
      ["ec2", "create-key-pair", "--key-name", "awsds-canary-probe", "--dry-run",
       "--region", "us-west-2"])
probe("region", "prod", "allow", None, "dryrun",
      "region: us-west-2 still works in Production",
      ["ec2", "create-key-pair", "--key-name", "awsds-canary-probe", "--dry-run",
       "--region", "us-west-2"])

# IAM answers in us-east-1 and is on AWS's NotAction list. One per account, because a region
# deny that breaks IAM breaks the account outright and the symptom is not obviously regional.
probe("region", "data", "allow", None, "ro", "region floor: iam:ListRoles in Data Governance",
      ["iam", "list-roles", "--max-items", "1"])
probe("region", "identity", "allow", None, "ro", "region floor: iam:ListRoles in Identity",
      ["iam", "list-roles", "--max-items", "1"])
probe("region", "staging", "allow", None, "ro", "region floor: iam:ListRoles in Staging",
      ["iam", "list-roles", "--max-items", "1"])
probe("region", "sandbox1", "allow", None, "ro", "region floor: iam:ListRoles in Sandbox 1",
      ["iam", "list-roles", "--max-items", "1"])
probe("region", "prod", "allow", None, "ro", "region floor: iam:ListRoles in Production",
      ["iam", "list-roles", "--max-items", "1"])

probe("region", "canary", "allow", None, "ro", "region floor: iam:ListRoles",
      ["iam", "list-roles", "--max-items", "1"])
probe("region", "canary", "allow", None, "ro", "region floor: budgets:DescribeBudgets",
      ["budgets", "describe-budgets", "--account-id", "@ACCT@"])
probe("region", "canary", "allow", None, "ro", "region floor: ce:GetCostAndUsage",
      ["ce", "get-cost-and-usage",
       "--time-period", "Start=2026-08-01,End=2026-08-02",
       "--granularity", "DAILY", "--metrics", "UnblendedCost"])
probe("region", "canary", "allow", None, "ro",
      "region floor: organizations:DescribeOrganization",
      ["organizations", "describe-organization"])

# ==========================================================================
# phase: rcp - awsds-org-rcp-perimeter (step 7.8). All floor: the absence of a
# deny probe here is the finding rather than an omission.
#
# An RCP denies principals from outside the organization. Producing one needs
# an identity this project does not have and will not create: there are no IAM
# users (guiding principle), no second organization, and no external IdP. Every
# principal the harness can produce carries aws:PrincipalOrgID = our org, the
# value that makes the deny not fire. A control whose principal the harness
# cannot produce is verified by reading (Lesson 22), and the reading is
# readback.py plus ./aws/org-policies.py, which run anyway.
#
# An anonymous request was considered and rejected as evidence: it is denied
# (aws:PrincipalOrgID does not populate, StringNotEqualsIfExists is therefore
# true), but a public request to any bucket here is already denied by account
# BPA and by the absence of a bucket policy, and the answer names no policy. A
# probe that passes for three reasons proves none of them (Lesson 20).
#
# What is measurable is the half that breaks things. This RCP names s3,
# dynamodb, sqs, kms, secretsmanager, ecr and two sts actions with a condition
# keyed on a value that is absent for whole classes of caller. A mistake does
# not show up as a hole; it shows up as the organization losing access to its
# own data stores, which is what the rows below detect.
# ==========================================================================

# The sts half, and the reason the RCP is attached to Policy Test before the root.
# EnforceOrgIdentitiesOnRoleAssumption names sts:AssumeRole and sts:SetContext, the two
# CT.STS.PV.1 names. The four it excludes (AssumeRoleWithSAML, AssumeRoleWithWebIdentity,
# SetSourceIdentity, TagSession) carry no AWS principal, so aws:PrincipalOrgID cannot populate
# and the IfExists form denies unconditionally: with them, Identity Center's SAML sign-in was
# refused in every member account on 2026-08-14 (SUP-012). The instrument is whether a session
# can still be obtained per account. ensure_session runs before each probe below and aborts the
# battery (exit 2) if it cannot, so these rows are the AssumeRole floor even though the call
# they make is trivial.
probe("rcp", "canary", "allow", None, "ro",
      "rcp floor: credentials still vend in Policy Canary",
      ["sts", "get-caller-identity"])
probe("rcp", "staging", "allow", None, "ro",
      "rcp floor: credentials still vend in Staging",
      ["sts", "get-caller-identity"])
probe("rcp", "data", "allow", None, "ro",
      "rcp floor: credentials still vend in Data Governance",
      ["sts", "get-caller-identity"])
probe("rcp", "identity", "allow", None, "ro",
      "rcp floor: credentials still vend in Identity",
      ["sts", "get-caller-identity"])
probe("rcp", "sandbox1", "allow", None, "ro",
      "rcp floor: credentials still vend in Sandbox 1",
      ["sts", "get-caller-identity"])
probe("rcp", "prod", "allow", None, "ro",
      "rcp floor: credentials still vend in Production",
      ["sts", "get-caller-identity"])

# One read per service named in the document. An empty result is a pass: the question is
# whether the call is authorized, not whether anything exists to return. These are the rows
# that would fail if a condition key were mistyped - a typo in `aws:PrincipalOrgID` denies
# everyone, and the failure is not subtle once it is being looked for.
probe("rcp", "canary", "allow", None, "ro", "rcp floor: s3 reachable",
      ["s3api", "list-buckets"])
probe("rcp", "canary", "allow", None, "ro", "rcp floor: dynamodb reachable",
      ["dynamodb", "list-tables", "--region", "us-west-2"])
probe("rcp", "canary", "allow", None, "ro", "rcp floor: sqs reachable",
      ["sqs", "list-queues", "--region", "us-west-2"])
probe("rcp", "canary", "allow", None, "ro", "rcp floor: kms reachable",
      ["kms", "list-aliases", "--limit", "1", "--region", "us-west-2"])
probe("rcp", "canary", "allow", None, "ro", "rcp floor: secretsmanager reachable",
      ["secretsmanager", "list-secrets", "--max-results", "1", "--region", "us-west-2"])
probe("rcp", "canary", "allow", None, "ro", "rcp floor: ecr reachable",
      ["ecr", "describe-repositories", "--max-results", "1", "--region", "us-west-2"])

# Repeated in Data Governance, which is where the buckets and the catalog will actually live
# (Stage 5a) and therefore where an RCP mistake costs something. The canary is empty by
# design, so a canary-only floor measures the policy against nothing.
probe("rcp", "data", "allow", None, "ro", "rcp floor: s3 reachable in Data Governance",
      ["s3api", "list-buckets"])
probe("rcp", "data", "allow", None, "ro", "rcp floor: kms reachable in Data Governance",
      ["kms", "list-aliases", "--limit", "1", "--region", "us-west-2"])
probe("rcp", "data", "allow", None, "ro", "rcp floor: ecr reachable in Data Governance",
      ["ecr", "describe-repositories", "--max-results", "1", "--region", "us-west-2"])
probe("rcp", "data", "allow", None, "ro", "rcp floor: glue still reads the catalog",
      ["glue", "get-databases", "--region", "us-west-2"])

# ==========================================================================
# phase: tags - awsds-org-scp-tag-enforcement (step 7.8, decision 5).
#
# The triple is the measurement, not any single row. The document is two
# statements, one per required key, because two keys in one Null block are
# ANDed and would deny only when both were missing - the opposite of the
# requirement. No denial message can name a Sid, so the two statements cannot
# be told apart by attribution; the middle row does it, supplying one tag and
# still being denied. Drop it and the AND bug passes.
#
# These may not run in Data Governance or Identity, whose per-OU documents deny
# ec2:RunInstances outright (7.6a): a deny there proves nothing about this
# document and AWS names only one policy (Lesson 20). Staging is the account
# where a launch is legitimate, which is what makes the third row meaningful.
# ==========================================================================

probe("tags", "canary", "deny", None, "dryrun", "tags: RunInstances with NO tags",
      ["ec2", "run-instances", "--dry-run", "--image-id", "@AMI@",
       "--instance-type", "t3.micro", "--subnet-id", "@SUBNET@",
       "--region", "us-west-2"])

# `Environment=org` is the enumerated value for every account that is not a workload
# environment - Management, Log Archive, Audit, Identity and this one. The SCP tests
# presence and not value, so this row would pass with any string; using the tag policy's
# own value keeps the two documents from drifting into disagreement about what a legal tag
# looks like.
probe("tags", "canary", "deny", None, "dryrun",
      "tags: RunInstances with Environment ONLY (catches the AND bug)",
      ["ec2", "run-instances", "--dry-run", "--image-id", "@AMI@",
       "--instance-type", "t3.micro", "--subnet-id", "@SUBNET@",
       "--region", "us-west-2",
       "--tag-specifications",
       "ResourceType=instance,Tags=[{Key=Environment,Value=org}]"])

probe("tags", "canary", "allow", None, "dryrun",
      "tags: RunInstances with BOTH tags must still work",
      ["ec2", "run-instances", "--dry-run", "--image-id", "@AMI@",
       "--instance-type", "t3.micro", "--subnet-id", "@SUBNET@",
       "--region", "us-west-2",
       "--tag-specifications",
       "ResourceType=instance,Tags=[{Key=Environment,Value=org},"
       "{Key=Project,Value=AWS-DataScience}]"])

# The same triple in Staging, the half that says the document constrains rather than forbids:
# Stage 4's VPN endpoint and Stage 7's GitLab both launch instances here, and an over-broad
# Resource element (`*` instead of `instance/*`) denies every launch, tagged or not, because
# aws:RequestTag does not populate for the subnet and security group the same call also
# references. The third row is the only thing that distinguishes the two.
probe("tags", "staging", "deny", None, "dryrun", "tags: RunInstances with NO tags (Staging)",
      ["ec2", "run-instances", "--dry-run", "--image-id", "@AMI@",
       "--instance-type", "t3.micro", "--subnet-id", "@SUBNET@",
       "--region", "us-west-2"])

probe("tags", "staging", "deny", None, "dryrun",
      "tags: RunInstances with Project ONLY (Staging)",
      ["ec2", "run-instances", "--dry-run", "--image-id", "@AMI@",
       "--instance-type", "t3.micro", "--subnet-id", "@SUBNET@",
       "--region", "us-west-2",
       "--tag-specifications",
       "ResourceType=instance,Tags=[{Key=Project,Value=AWS-DataScience}]"])

probe("tags", "staging", "allow", None, "dryrun",
      "tags: a properly tagged launch still works (Staging)",
      ["ec2", "run-instances", "--dry-run", "--image-id", "@AMI@",
       "--instance-type", "t3.micro", "--subnet-id", "@SUBNET@",
       "--region", "us-west-2",
       "--tag-specifications",
       "ResourceType=instance,Tags=[{Key=Environment,Value=staging},"
       "{Key=Project,Value=AWS-DataScience}]"])

# ==========================================================================
# phase: decl - awsds-org-declarative-ec2 (step 7.8).
#
# These probes carry no --dry-run, unlike every other ec2 probe in this file. A
# declarative policy is enforced in the service's control plane, not in
# authorization (AWS Organizations user guide, "How declarative policies work").
# `--dry-run` stops after authorization and returns DryRunOperation, so a
# dry-run form would come back ALLOWED whether the policy is attached or not,
# reading as a hole in the ceiling that is not one, on every run (Lesson 5).
#
# They are canary-only because each flips one account setting if and only if the
# declarative policy is not doing its job. The canary holds no AMI, no snapshot
# and no instance, so they are inert there even when they succeed, and each has
# a one-command undo written next to it and repeated in the runbook's cleanup
# step. If any comes back ALLOWED, run the undo before anything else.
#
# ./aws/declarative-ec2.py reads the resulting values, which is the
# authoritative check. These rows answer a different question: that the account
# is refused when it tries to change them, and that the caller receives our
# exception message rather than AWS's default. The outcome column carries
# `custom-message` or `AWS-default-msg`, and the second means the
# exception_message did not survive the upload.
# ==========================================================================

# undo: aws ec2 enable-image-block-public-access --image-block-public-access-state block-new-sharing
probe("decl", "canary", "deny", None, "creates", "decl: ec2:DisableImageBlockPublicAccess",
      ["ec2", "disable-image-block-public-access", "--region", "us-west-2"])

# undo: aws ec2 enable-snapshot-block-public-access --state block-all-sharing
probe("decl", "canary", "deny", None, "creates",
      "decl: ec2:DisableSnapshotBlockPublicAccess",
      ["ec2", "disable-snapshot-block-public-access", "--region", "us-west-2"])

# This probe enables rather than disables: the policy asserts the console is off, so the
# change it must refuse is turning it on.
# undo: aws ec2 disable-serial-console-access --region us-west-2
probe("decl", "canary", "deny", None, "creates", "decl: ec2:EnableSerialConsoleAccess",
      ["ec2", "enable-serial-console-access", "--region", "us-west-2"])

# This asks for IMDSv1, the one setting the document leaves as a default rather than a
# ceiling: http_tokens_enforced is not set (7.8), so a per-launch override is still legal.
# This row is about the account default, which the policy does own.
# undo: aws ec2 modify-instance-metadata-defaults --http-tokens required --region us-west-2
probe("decl", "canary", "deny", None, "creates",
      "decl: ec2:ModifyInstanceMetadataDefaults to optional",
      ["ec2", "modify-instance-metadata-defaults", "--http-tokens", "optional",
       "--region", "us-west-2"])

# The floor: reading the settings must keep working in every account, because
# ./aws/declarative-ec2.py depends on exactly these four calls and a policy that broke them
# would leave the project with no instrument.
probe("decl", "canary", "allow", None, "ro", "decl floor: read image BPA state",
      ["ec2", "get-image-block-public-access-state", "--region", "us-west-2"])
probe("decl", "canary", "allow", None, "ro", "decl floor: read snapshot BPA state",
      ["ec2", "get-snapshot-block-public-access-state", "--region", "us-west-2"])
probe("decl", "canary", "allow", None, "ro", "decl floor: read serial console status",
      ["ec2", "get-serial-console-access-status", "--region", "us-west-2"])
probe("decl", "canary", "allow", None, "ro", "decl floor: read IMDS defaults",
      ["ec2", "get-instance-metadata-defaults", "--region", "us-west-2"])
probe("decl", "staging", "allow", None, "ro", "decl floor: read IMDS defaults (Staging)",
      ["ec2", "get-instance-metadata-defaults", "--region", "us-west-2"])

# Launching with IMDSv1 explicitly requested. The row expects an allow: without
# http_tokens_enforced the account default is a default, and a launch may override it. It
# exists so that the day 7.8's follow-up sets http_tokens_enforced, the expectation flips to
# `deny` and the battery measures the change instead of assuming it.
probe("decl", "staging", "allow", None, "dryrun",
      "decl: a launch may still ask for IMDSv1 (no http_tokens_enforced yet)",
      ["ec2", "run-instances", "--dry-run", "--image-id", "@AMI@",
       "--instance-type", "t3.micro", "--subnet-id", "@SUBNET@",
       "--region", "us-west-2", "--metadata-options", "HttpTokens=optional",
       "--tag-specifications",
       "ResourceType=instance,Tags=[{Key=Environment,Value=staging},"
       "{Key=Project,Value=AWS-DataScience}]"])
