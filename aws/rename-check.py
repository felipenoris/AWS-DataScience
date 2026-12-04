#!/usr/bin/env -S uv run --quiet
"""rename-check.py - `Staging Account`, the account Stage 6b made of `Development`: its name
and OU, its domain association, its lake share and its persona set.

needs:    a live SSO session, the only prerequisite:

              aws sso login --sso-session awsds

run:      ./aws/rename-check.py                  # every awsds-* profile
          ./aws/rename-check.py awsds-infra-staging  # only the ones named (partial reading)
writes:   aws/output/rename-check.txt   (untracked - see .gitignore)
reads:    organizations:ListAccounts, ListParents, DescribeOrganizationalUnit,
          sso-admin:ListPermissionSetsProvisionedToAccount, DescribePermissionSet,
          datazone:ListEnvironmentBlueprintConfigurations, ListDomains,
          ram:GetResourceShares, lakeformation:ListPermissions,
          sts:GetCallerIdentity.  It never creates, updates or deletes anything.
exits:    0 all checks passed | 1 a call failed | 2 a check FAILED
"""

# Stage 6b converted `Development`, an Interactive member of the SageMaker Unified Studio
# domain, into the headless `Staging` deployment target on 2026-09-06: a rename, an OU move, an
# SMUS unwind, a Lake Formation share revocation and a persona swap, across four accounts. Two
# later stages gave back two of the surfaces it removed. Stage 9 decision 3 gave Staging a
# read-only share of the lake. Stage 19 decision 6 (b) associated it with the domain again on
# 2026-11-11 and gave it a deployment project, whose blueprint configurations the Workloads
# document's DenyDataZoneEntirely lets `InfrastructureAccess` manage. Each half is visible in
# another instrument - studio.py the association, deploytargets.py the grants,
# list-identities.py the assignments - and this file reads them against each other from the
# four accounts that hold them (Lesson 31). Each check passes on the state those stages left
# and fails on its loss; the pre-6b name, OU or persona set is a regression.
#
# What it cannot see, since an empty listing and a missing read look alike:
#   - The Account Factory provisioned product's parameters, visible only from Management,
#     which holds no profile here. Service Catalog's `AccountName` does not follow an
#     out-of-band `PutAccountName` (read in that console, Stage 6b log, 2026-09-06).
#   - The account's OU as Control Tower sees it. This file reads Organizations; a
#     `Moved member account` drift is a Control Tower concept and shows in its console.
#   - The state migration (Recipe E). `./scripts/slices.py check` and an empty plan are
#     that half's evidence, not an AWS read.

from __future__ import annotations

import json
import sys

from awslib import cmdline, context, profiles
from awslib.awscli import AwsCli, ErrorLog, head2
from awslib.report import Checks, Report, failed_calls_epilogue, note

OUT_NAME = "rename-check.txt"

# The account under conversion, by both of its names. Resolution is by exact vended name
# (every Account Factory account carries an ` Account` suffix) and never by a prefix
# match: a closed account stays in the roster for its 90 days, and a loose match finds it.
OLD_NAME = "Development Account"
NEW_NAME = "Staging Account"

OLD_OU = "Interactive"
NEW_OU = "Workloads"

# The profile that reads the organization. Organizations is administered from Identity
# (D10), and every read below is a describe.
ORG_PROFILE = "awsds-infra-identity"

# The member profile. Both spellings are tried, so the file runs from a machine whose
# ~/.aws/config still holds the old one; `awsds-infra-dev` stopped resolving on 2026-09-06, when
# the profile was renamed (step 5.0).
MEMBER_PROFILES = ("awsds-infra-dev", "awsds-infra-staging")

# The producer of the lake share, and the account that owns the registry policies.
PRODUCER_PROFILE = "awsds-infra-data"

# What D18 says the account may hold once it is a Workload deployment target. A set
# rather than a list: the order permission sets come back in is the API's business.
STAGING_SETS = {"InfrastructureAccess", "DataScientistStagingAccess", "DeploymentManagerAccess"}
# What it must not hold. `DataScientistAccess` is read-write; `DevEnvStewardAccess` is an
# image steward's, and a headless account has no images to steward.
FORBIDDEN_SETS = {"DataScientistAccess", "DevEnvStewardAccess"}


def main(argv: list) -> int:
    cmdline.check(argv, __doc__)
    ctx = context.locate(__file__)
    out_path = ctx.out_file(OUT_NAME)
    out_label = ctx.out_label(OUT_NAME)

    selected, source = profiles.select(argv)

    errors = ErrorLog()
    callers = profiles.preflight(selected, errors, out_label=out_label)
    live = {c.profile: c for c in callers if c.live}
    checks = Checks()

    def cli_for(profile: str) -> AwsCli:
        return AwsCli(profile=profile, region=context.REGION, errors=errors, echo_profile=True)

    def logerr(profile: str, what: str, err: str) -> None:
        errors.entries.append(f"[{profile}] aws {what}\n    {head2(err)}")

    # ------------------------------------------------------- 1. the roster: name and OU
    acct_id = None
    acct_name = "(not read)"
    acct_ou = "(not read)"
    roster_rows: list = []
    if ORG_PROFILE in live:
        cli = cli_for(ORG_PROFILE)
        note(f"reading the organization as {ORG_PROFILE} ...")
        res = cli.run(
            "organizations",
            "list-accounts",
            "--query",
            "Accounts[?Status=='ACTIVE'].[Name,Id]",
            "--output",
            "json",
            log=False,
        )
        if not res.ok:
            logerr(ORG_PROFILE, "organizations list-accounts", res.stderr)
        else:
            for name, ident in json.loads(res.stdout or "[]"):
                roster_rows.append((name, ident))
                if name in (OLD_NAME, NEW_NAME):
                    acct_id, acct_name = ident, name
        if acct_id:
            r = cli.run(
                "organizations",
                "list-parents",
                "--child-id",
                acct_id,
                "--query",
                "Parents[0].Id",
                "--output",
                "text",
                log=False,
            )
            if r.ok and r.stdout.strip() not in ("", "None"):
                parent = r.stdout.strip()
                r2 = cli.run(
                    "organizations",
                    "describe-organizational-unit",
                    "--organizational-unit-id",
                    parent,
                    "--query",
                    "OrganizationalUnit.Name",
                    "--output",
                    "text",
                    log=False,
                )
                acct_ou = r2.stdout.strip() if r2.ok else "(call failed)"
            else:
                acct_ou = "(root, or the call failed)"

    # --------------------------------------------- 2. the permission sets on the account
    sets_on_account: list = []
    if ORG_PROFILE in live and acct_id:
        cli = cli_for(ORG_PROFILE)
        inst = cli.run(
            "sso-admin",
            "list-instances",
            "--query",
            "Instances[0].InstanceArn",
            "--output",
            "text",
            log=False,
        )
        if inst.ok and inst.stdout.strip() not in ("", "None"):
            instance_arn = inst.stdout.strip()
            r = cli.run(
                "sso-admin",
                "list-permission-sets-provisioned-to-account",
                "--instance-arn",
                instance_arn,
                "--account-id",
                acct_id,
                "--query",
                "PermissionSets[]",
                "--output",
                "json",
                log=False,
            )
            if r.ok:
                for ps_arn in json.loads(r.stdout or "[]"):
                    d = cli.run(
                        "sso-admin",
                        "describe-permission-set",
                        "--instance-arn",
                        instance_arn,
                        "--permission-set-arn",
                        ps_arn,
                        "--query",
                        "PermissionSet.Name",
                        "--output",
                        "text",
                        log=False,
                    )
                    sets_on_account.append(d.stdout.strip() if d.ok else "(name unread)")
            else:
                logerr(
                    ORG_PROFILE, "sso-admin list-permission-sets-provisioned-to-account", r.stderr
                )

    # ------------------------------------- 3. the member's own DataZone and RAM surfaces
    member_profile = next((p for p in MEMBER_PROFILES if p in live), None)
    blueprints = "(not read)"
    ram_shares = "(not read)"
    if member_profile:
        cli = cli_for(member_profile)
        note(f"reading the member as {member_profile} ...")
        dom = cli.run(
            "datazone",
            "list-domains",
            "--query",
            "items[?status=='AVAILABLE'].id",
            "--output",
            "json",
            log=False,
            tolerate="AccessDenied",
        )
        if dom.tolerated:
            # DenyDataZoneEntirely excepts InfrastructureAccess (Stage 19 decision 6 (b)), so a
            # refusal to the infrastructure profile is that exception gone: "cannot even ask",
            # a different fact from "no configurations" (Lesson 13).
            blueprints = "(datazone denied)"
        elif dom.ok:
            ids = json.loads(dom.stdout or "[]")
            if not ids:
                blueprints = "no domain visible (the association is gone)"
            else:
                counts = []
                for did in ids:
                    r = cli.run(
                        "datazone",
                        "list-environment-blueprint-configurations",
                        "--domain-identifier",
                        did,
                        "--query",
                        "length(items)",
                        # JSON: under text the CLI prints the count once per page (SUP-327), and
                        # RC-3's parse of `<domain>=<count>` fails on the second line.
                        "--output",
                        "json",
                        log=False,
                        tolerate="AccessDenied",
                    )
                    if r.tolerated:
                        counts.append(f"{did}=denied")
                    elif r.ok:
                        counts.append(f"{did}={r.stdout.strip()}")
                    else:
                        counts.append(f"{did}=failed")
                blueprints = " ".join(counts)
        else:
            logerr(member_profile, "datazone list-domains", dom.stderr)
            blueprints = "(call failed)"

        r = cli.run(
            "ram",
            "get-resource-shares",
            "--resource-owner",
            "OTHER-ACCOUNTS",
            "--query",
            "resourceShares[?status=='ACTIVE'].name",
            "--output",
            "json",
            log=False,
            tolerate="AccessDenied",
        )
        if r.tolerated:
            ram_shares = "(read denied)"
        elif r.ok:
            names = json.loads(r.stdout or "[]")
            ram_shares = ", ".join(names) if names else "(none)"
        else:
            logerr(member_profile, "ram get-resource-shares", r.stderr)
            ram_shares = "(call failed)"

    # ------------------------------------ 4. the producer side: does a grant name it still
    lf_grants = "(not read)"
    if PRODUCER_PROFILE in live and acct_id:
        cli = cli_for(PRODUCER_PROFILE)
        note(f"reading the lake's grants as {PRODUCER_PROFILE} ...")
        # The principal is a filter here, not a parameter. Measured 2026-09-05 (Stage 6b
        # step 0.4): `list-permissions --principal <account>` without `--resource` is
        # refused - "Resource is mandatory if Principal is set in the input" - so the call
        # answers `(call failed)` in the before state and identically in the after one
        # (Lesson 13). The catalog is listed whole instead, every page, since the CLI has no
        # paginator for ListPermissions, and the account matched client-side; the estate
        # holds tens of permissions, not thousands.
        listing = cli.pages("lakeformation", "list-permissions", tolerate="AccessDenied")
        if listing.last.tolerated:
            lf_grants = "(read denied)"
        elif not listing.last.ok:
            lf_grants = "(call failed)"
        elif not listing.complete:
            lf_grants = "(not read to its last page)"
        else:
            lf_grants = str(
                sum(
                    1
                    for e in listing.items("PrincipalResourcePermissions")
                    if (e.get("Principal") or {}).get("DataLakePrincipalIdentifier") == acct_id
                )
            )

    # -------------------------------------------------------------------------- the checks
    #
    # Each check passes on the state Stages 6b, 9 and 19 left and fails on its loss. A `note`
    # is a reading this run could not take.

    # RC-1: the name.
    if acct_name == NEW_NAME:
        checks.ok("RC-1", "the account's name", NEW_NAME)
    elif acct_name == OLD_NAME:
        checks.fail(
            "RC-1",
            "the account's name",
            f"{OLD_NAME} - the name Stage 6b changed on 2026-09-06 is back, and two code "
            f"sites resolve the account as '{NEW_NAME}'.",
        )
    else:
        checks.fail(
            "RC-1",
            "the account's name",
            f"neither name found in the ACTIVE roster (read: {acct_name}). Either the "
            "rename used a different string - the vended pattern is '<name> Account' and "
            "two code sites resolve on it - or this profile cannot read Organizations.",
        )

    # RC-2: the OU, against the name. The pair is the check, not either alone.
    if acct_ou == NEW_OU and acct_name == NEW_NAME:
        checks.ok("RC-2", "the account's OU", NEW_OU)
    elif acct_ou in (OLD_OU, NEW_OU):
        checks.fail(
            "RC-2",
            "the account's OU",
            f"name={acct_name}, OU={acct_ou} - Stage 6b step 3 left the pair {NEW_NAME} in "
            f"{NEW_OU} on 2026-09-06, and the two name-keyed code sites plan against it.",
        )
    else:
        checks.note("RC-2", "the account's OU", acct_ou)

    # RC-3: the SMUS surface. The account is associated with the domain and holds the deployment
    # project's blueprint configurations (Stage 19 steps 4.2 and 4.4), which the infrastructure
    # profile reaches through DenyDataZoneEntirely's exception (decision 6 (b)).
    if blueprints == "(not read)":
        checks.note("RC-3", "the SMUS surface", "no member profile authenticated")
    elif blueprints == "(call failed)":
        checks.note("RC-3", "the SMUS surface", "the domain listing failed - see section 5")
    elif blueprints == "(datazone denied)":
        checks.fail(
            "RC-3",
            "the SMUS surface",
            "datazone is denied to the infrastructure profile - DenyDataZoneEntirely's "
            "exception for InfrastructureAccess (Stage 19 decision 6 (b)) is gone, and "
            "staging/studio/ manages the deployment project through it.",
        )
    elif "no domain visible" in blueprints:
        checks.fail(
            "RC-3",
            "the SMUS surface",
            "no domain visible - the association of 2026-11-11 (Stage 19 step 4.2) is gone; "
            "./aws/studio.py reads it.",
        )
    else:
        counts = dict(tok.split("=", 1) for tok in blueprints.split())
        unread = sorted(d for d, n in counts.items() if not n.isdigit() and n != "denied")
        empty = sorted(d for d, n in counts.items() if n in ("0", "denied"))
        if unread:
            checks.note("RC-3", "the SMUS surface", f"{blueprints} - see section 5")
        elif empty:
            checks.fail(
                "RC-3",
                "the SMUS surface",
                f"{blueprints} - the domain answers with no configuration or a refusal, where "
                "staging/studio/ holds Tooling and DataLake (Stage 19 step 4.4).",
            )
        else:
            checks.ok(
                "RC-3",
                "the SMUS surface",
                f"{blueprints} - the deployment project's configurations (Stage 19 step 4.4, "
                "Tooling and DataLake); ./aws/studio.py judges them",
            )

    # RC-4: the RAM shares the account holds, by family. The `DataZone-*` share carries the
    # domain's association (`ram associate-resource-share`, SUP-349); the `LakeFormation-V4-*`
    # shares carry the lake's read-only share. Reporting them as one number would hide the loss
    # of either.
    if ram_shares == "(not read)":
        checks.note("RC-4", "the domain's RAM share", "no member profile authenticated")
    elif ram_shares.startswith("(") and ram_shares != "(none)":
        checks.note("RC-4", "the domain's RAM share", ram_shares)
    else:
        names = [] if ram_shares == "(none)" else [n.strip() for n in ram_shares.split(",")]
        datazone = [n for n in names if n.startswith("DataZone")]
        lake = [n for n in names if n.startswith("LakeFormation")]
        other = [n for n in names if n not in datazone and n not in lake]
        if datazone:
            checks.ok(
                "RC-4",
                "the domain's RAM share",
                f"{', '.join(datazone)} - the association since 2026-11-11 (Stage 19 step 4.2)",
            )
        else:
            checks.fail(
                "RC-4",
                "the domain's RAM share",
                "no DataZone share held - the association of 2026-11-11 (Stage 19 step 4.2) "
                "is carried by one.",
            )
        if lake:
            checks.ok(
                "RC-4b",
                "the lake's RAM shares",
                f"{', '.join(lake)} - the lake's read-only share (Stage 9 decision 3)",
            )
        else:
            checks.fail(
                "RC-4b",
                "the lake's RAM shares",
                "no LakeFormation-V4 share held - Staging reads the governed lake through "
                "them (Stage 9 decision 3).",
            )
        if other:
            checks.note("RC-4c", "other RAM shares held", ", ".join(other))

    # RC-5: the persona set, against D18's row.
    if not sets_on_account:
        checks.note(
            "RC-5", "the permission sets", "none read (no org profile, or none provisioned)"
        )
    else:
        held = set(sets_on_account)
        wrong = sorted(held & FORBIDDEN_SETS)
        missing = sorted(STAGING_SETS - held)
        if wrong:
            checks.fail(
                "RC-5",
                "the permission sets",
                f"{', '.join(wrong)} provisioned on {acct_name} in {acct_ou} - D18 gives "
                "Staging read-only personas and nothing else, and the assignment is removed "
                "BEFORE the customer-managed vending policy it references (Stage 6b step 2).",
            )
        elif missing:
            checks.fail(
                "RC-5",
                "the permission sets",
                f"holds {', '.join(sorted(held))}; missing {', '.join(missing)} from D18's row "
                "(applied 2026-09-06)",
            )
        else:
            checks.ok("RC-5", "the permission sets", ", ".join(sorted(held)))

    # RC-6: the lake's grants naming the account. Staging reads the governed lake in place,
    # read-only (Stage 9 decision 3, D20 amended); deploytargets.py DT-8 judges each grant.
    if lf_grants in ("(not read)", "(read denied)", "(call failed)", "(not read to its last page)"):
        checks.note("RC-6", "Lake Formation grants naming the account", lf_grants)
    elif lf_grants == "0":
        checks.fail(
            "RC-6",
            "Lake Formation grants naming the account",
            "none - Staging reads the governed lake through them since Stage 9 (decision 3).",
        )
    else:
        checks.ok(
            "RC-6",
            "Lake Formation grants naming the account",
            f"{lf_grants} - the read-only share (Stage 9 decision 3); ./aws/deploytargets.py "
            "DT-8 judges each grant",
        )

    # --------------------------------------------------------------------------- the report
    with open(out_path, "w", encoding="utf-8") as stream:
        rep = Report(stream)

        rep.banner("rename-check - Staging Account: name, OU, domain association, lake share")
        rep.text(f"""generated : {context.utc_stamp()}
profiles  : {source}
region    : {context.REGION}
produced  : aws/rename-check.py   (index: aws/INDEX.md)

SECTIONS
  1. Which accounts were measured, and as whom
  2. The account
  3. The SMUS and lake surfaces
  4. CHECKS
  5. Calls that failed

HOW TO READ THIS FILE
  - Every check passes on the state Stages 6b, 9 and 19 left: Staging Account in
    Workloads, associated with the domain and holding the deployment project's
    blueprint configurations, reading the lake through a read-only share, with
    D18's persona set. The pre-6b name, OU or persona set is a regression.
  - THIS FILE READS ORGANIZATIONS, NOT CONTROL TOWER. A "Moved member account"
    drift, and whether the Account Factory provisioned product's AccountName
    followed the rename, are visible only from Management.

THIS FILE IS NOT VERSIONED (aws/output/ is in .gitignore) AND CONTAINS ACCOUNT IDS.
Do not copy one into a tracked file.""")

        rep.h1("1. Which accounts were measured, and as whom")
        rep.tabulate(
            ["PROFILE\tACCOUNT\tCALLER ARN"]
            + [f"{c.profile}\t{c.account or '-'}\t{c.arn or '(failed)'}" for c in callers]
        )

        rep.h1("2. The account")
        rep.tabulate(
            [
                "FACT\tREADING",
                f"name\t{acct_name}",
                f"account id\t{acct_id or '(not resolved)'}",
                f"OU\t{acct_ou}",
                f"permission sets\t{', '.join(sorted(sets_on_account)) or '(none read)'}",
                f"member profile used\t{member_profile or '(none authenticated)'}",
            ]
        )
        rep.text("""
The name is resolved by EXACT match against the ACTIVE roster. Every Account
Factory account carries an ' Account' suffix, and a closed account stays in the
list for its 90 days - which is why nothing here matches on a prefix.""")

        rep.h1("3. The SMUS and lake surfaces")
        rep.tabulate(
            [
                "SURFACE\tREADING\tWRITTEN BY",
                f"blueprint configurations\t{blueprints}\tstaging/studio/ (Stage 19 step 4.4)",
                f"RAM shares from other accounts\t{ram_shares}\tthe domain account and the producer",
                f"Lake Formation grants\t{lf_grants}\tthe producer (Stage 9 decision 3)",
            ]
        )

        rep.h1("4. CHECKS")
        rep.checks_table(checks)
        n_fail = checks.n_fail()
        rep.line()
        rep.line(f"{n_fail} check(s) FAILED.")
        rep.text("""
What the checks are:
  RC-1  the account's name is Staging Account, exactly (Stage 6b step 3)
  RC-2  name and OU agree: Staging Account in Workloads (Stage 6b step 3)
  RC-3  the domain is visible and holds the deployment project's blueprint
        configurations (Stage 19 steps 4.2 and 4.4); fails when datazone is
        denied to InfrastructureAccess, the exception of decision 6 (b)
  RC-4  the DataZone RAM share that carries the domain's association (Stage 19
        step 4.2); RC-4b the lake's LakeFormation-V4-* shares (Stage 9
        decision 3), and RC-4c anything else the account is shared into
  RC-5  the persona set is D18's row, with no read-write and no image steward
  RC-6  Lake Formation grants name the account: the read-only share (Stage 9
        decision 3), each judged by ./aws/deploytargets.py DT-8""")

        rep.h1("5. Calls that failed")
        failed_calls_epilogue(rep, errors)
        rep.line()
        rep.line("Regenerate with:  ./aws/rename-check.py")

    n_fail = checks.n_fail()
    note("")
    if errors:
        note(f"wrote {out_label} (some calls FAILED - see section 5)")
        return 1
    if n_fail > 0:
        note(f"wrote {out_label} ({n_fail} CHECK(S) FAILED - see section 4)")
        return 2
    note(f"wrote {out_label} (all checks passed)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
