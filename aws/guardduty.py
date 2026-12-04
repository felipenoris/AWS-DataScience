#!/usr/bin/env -S uv run --quiet
"""guardduty.py - Stage 15's evidence, per account, side by side: the detector each account
holds, every protection-plan feature on each detector, and the delegated-administrator
registration visible from Identity.

needs:    a live SSO session, the only prerequisite:

              aws sso login --sso-session awsds

run:      ./aws/guardduty.py                  # every awsds-* profile
          ./aws/guardduty.py awsds-infra-identity   # only the ones named
          python3 aws/guardduty.py -          # CloudShell, ambient credentials
writes:   aws/output/guardduty.txt   (untracked - see .gitignore)
reads:    guardduty:ListDetectors, GetDetector,
          organizations:ListDelegatedAdministrators, sts:GetCallerIdentity.
          It never creates, updates or deletes anything.
exits:    0 all checks passed | 1 a call failed | 2 a check FAILED
"""

# Coverage is read across every account at once: one account silently uncovered is the
# finding. Every protection plan but Runtime Monitoring arrives ON (Stage 15 step 0; AI
# Protection's default is verification ii's reading) and step 3 switches them off, so an
# ENABLED reading here is either drift or an unfinished step 3. Steps 2 and 3 are console
# or CLI acts in Audit, or decision 4's alternative: GuardDuty's Organizations policy
# (GUARDDUTY_POLICY) attached at the root, every plan disabled. Step 1's delegation is an
# act under either, and the checks read the detectors the same way.
#
# These checks were VP-8 in ./aws/vpn.py; they are GD-* here, and VP-8 stays RETIRED there
# rather than renumbered - the Stage 4 log's readings cite it by that name.
#
# What it cannot see, since an empty listing and a missing account look alike:
#   - GuardDuty's org configuration (auto-enable ALL, the per-plan NONE list) lives in
#     Audit, which holds no CLI profile (D33/D34): it is verified in the Audit console or
#     CloudShell, never here. Under decision 4's policy the policy document replaces it.
#     This file reads neither, only the members' detectors and the delegation
#     registration, and does not print a feature's ManagedBy, GUARDDUTY_POLICY on a
#     feature the policy manages.
#   - Management's own detector (Stage 15 step 2a, decision 3) is outside every profile
#     here; read it from its CloudShell.
#   - The findings route (step 4) is proven by a sample finding arriving by e-mail, not by
#     a describe call (Lesson 20).

from __future__ import annotations

import json
import sys

from awslib import cmdline, context, profiles
from awslib.awscli import AwsCli, ErrorLog, head2
from awslib.report import Checks, Report, failed_calls_epilogue, note

OUT_NAME = "guardduty.txt"

IDENTITY_PROFILE = "awsds-infra-identity"

# The optional protection plans. Enabling GuardDuty turns on every one of them except
# Runtime Monitoring (documented 2026-08-18, Stage 15 step 0; AI Protection's default is
# verification ii's reading), so step 3 is a switch-off, and GD-3 is written against the
# whole set rather than only S3 Protection and Malware Protection for EC2 (Stage 11 step 4's
# pair). The check is not driven by this tuple: the report prints every feature the API
# returns and the check fails on any that reads ENABLED but the foundational sources below,
# so a protection plan AWS adds later is measured the day it appears (Lesson 23). The names
# below only fix the report's column order; anything unknown is appended in the API's own
# order.
KNOWN_FEATURES = (
    "S3_DATA_EVENTS",
    "EKS_AUDIT_LOGS",
    "EBS_MALWARE_PROTECTION",
    "RDS_LOGIN_EVENTS",
    "LAMBDA_NETWORK_LOGS",
    "AI_PROTECTION",
    "RUNTIME_MONITORING",
)

# The foundational sources. GetDetector's result enum for Features lists them beside the
# plans, and no create or update input names them (the AWS CLI 2.37.12 model, read
# 2026-10-20): they are on while the detector is, so GD-3 reads past them and the report
# still prints them.
FOUNDATIONAL = ("CLOUD_TRAIL", "DNS_LOGS", "FLOW_LOGS")


def main(argv: list) -> int:
    cmdline.check(argv, __doc__)
    ctx = context.locate(__file__)
    out_path = ctx.out_file(OUT_NAME)
    out_label = ctx.out_label(OUT_NAME)

    selected, source = profiles.select(argv)

    errors = ErrorLog()
    callers = profiles.preflight(selected, errors, out_label=out_label)
    live = [c.profile for c in callers if c.live]
    checks = Checks()

    def cli_for(profile: str) -> AwsCli:
        return AwsCli(profile=profile, region=context.REGION, errors=errors, echo_profile=True)

    def logerr(profile: str, what: str, err: str) -> None:
        errors.entries.append(f"[{profile}] aws {what}\n    {head2(err)}")

    # ----------------------------------------------------------------- detectors, per account
    gd_rows: list = []  # (profile, detector id or '-', status, protection-plan summary)
    for p in live:
        cli = cli_for(p)
        note(f"measuring {p} ...")
        res = cli.run(
            "guardduty",
            "list-detectors",
            "--query",
            "DetectorIds[0]",
            "--output",
            "text",
            log=False,
        )
        if not res.ok:
            logerr(p, "guardduty list-detectors", res.stderr)
            gd_rows.append((p, "-", "(call failed)", "-"))
            continue
        det = res.stdout.strip()
        if not det or det == "None":
            gd_rows.append((p, "-", "no detector", "-"))
            continue
        r = cli.run(
            "guardduty", "get-detector", "--detector-id", det, "--output", "json", log=False
        )
        if not r.ok:
            logerr(p, f"guardduty get-detector {det}", r.stderr)
            gd_rows.append((p, det, "(call failed)", "-"))
            continue
        doc = json.loads(r.stdout or "{}")
        status = doc.get("Status", "?")
        feat = {f.get("Name"): f.get("Status") for f in doc.get("Features", [])}
        ordered = [n for n in KNOWN_FEATURES if n in feat] + [
            n for n in feat if n not in KNOWN_FEATURES
        ]
        plans = " ".join(f"{n}={feat[n]}" for n in ordered) or "(no features reported)"
        gd_rows.append((p, det, status, plans))

    # ----------------------------------------------------------- the delegation, one read
    delegation = "(not read)"
    if IDENTITY_PROFILE in live:
        cli = cli_for(IDENTITY_PROFILE)
        res = cli.run(
            "organizations",
            "list-delegated-administrators",
            "--service-principal",
            "guardduty.amazonaws.com",
            "--query",
            "DelegatedAdministrators[].[Id,Name,Status]",
            "--output",
            "text",
            log=False,
            tolerate="AccessDenied",
        )
        if res.tolerated:
            delegation = "(read denied from Identity - check from Management)"
        elif res.ok:
            delegation = res.stdout.strip() or "(none registered)"
        else:
            logerr(IDENTITY_PROFILE, "organizations list-delegated-administrators", res.stderr)
            delegation = "(call failed)"

    # -------------------------------------------------------------------------- the checks
    # GD-1: the delegation is registered to Audit (step 1). Before Stage 15 the absence is
    # the expected state; after it, an empty registration is the whole stage undone.
    if IDENTITY_PROFILE in live:
        if delegation == "(none registered)":
            checks.note(
                "GD-1",
                "delegated administrator",
                "none registered - expected before Stage 15 step 1.",
            )
        elif delegation == "(call failed)":
            checks.fail(
                "GD-1",
                "delegated administrator",
                "the delegation read itself failed (section 5) - a failed read is not an "
                "expected absence (Lesson 13); rerun before reading anything else here.",
            )
        elif delegation.startswith("(read denied"):
            checks.note("GD-1", "delegated administrator", delegation)
        elif "Audit" in delegation and "ACTIVE" in delegation:
            checks.ok("GD-1", "delegated administrator", "guardduty.amazonaws.com -> Audit, ACTIVE")
        else:
            checks.fail(
                "GD-1",
                "delegated administrator",
                f"{delegation} - Stage 15 step 1 names Audit, and the delegated "
                "administrator must be the same account in every Region.",
            )

    # GD-2: a detector ENABLED in every measured account (step 2's auto-enable ALL). One
    # account without one while others have theirs is a gap, with one documented exception:
    # up to 24 h of propagation.
    detectors = [r for r in gd_rows if r[1] != "-" and r[2] not in ("(call failed)",)]
    if not detectors:
        checks.note(
            "GD-2",
            "GuardDuty detectors",
            "none in any measured account - expected before Stage 15 step 1.",
        )
    else:
        for p, det, status, plans in gd_rows:
            if det == "-" and status == "no detector":
                checks.fail(
                    "GD-2",
                    f"GuardDuty in {p}",
                    "no detector while other accounts have one - auto-enable did not reach "
                    "this account. Within 24 h of step 2 this is the documented propagation "
                    "window (a Risks row), not drift; standing longer, it is verification "
                    "(i)'s residual failing.",
                )
            elif det != "-" and status != "ENABLED":
                checks.fail("GD-2", f"GuardDuty in {p}", f"detector {det} status {status}")
            elif det != "-":
                checks.ok("GD-2", f"GuardDuty in {p}", "ENABLED")

    # GD-3: every optional protection plan off, on every detector this file can read
    # (steps 0/3); the foundational sources are not plans. They arrive ENABLED, so this check
    # reads red between step 1 and the end of step 3. If decision 1's option (b), the trial
    # window, is taken instead, flip this check rather than living with the red (the VP-7
    # precedent, Stage 4).
    for p, det, status, plans in gd_rows:
        if det == "-" or status != "ENABLED":
            continue
        enabled = [tok.split("=", 1)[0] for tok in plans.split() if tok.endswith("=ENABLED")]
        bad_feat = [n for n in enabled if n not in FOUNDATIONAL]
        if bad_feat:
            checks.fail(
                "GD-3",
                f"protection plans in {p}",
                f"{' '.join(bad_feat)} ENABLED - every optional plan arrives ON and step 3 "
                "switches it off; the paid ones are decided in Stage 11 step 4 against a "
                "real bill, not before. In a MEMBER account the fix is UpdateMemberDetectors "
                "from Audit, or decision 4's alternative, a GUARDDUTY_POLICY with the plan "
                "disabled; on AUDIT'S OWN detector UpdateDetector is denied by "
                "DenyGuardDutyTampering - that is decision 1, not a console click. Of the "
                "update calls only UpdateDetector names AI_ANALYST, so its switch-off is "
                "decision 1 in any member account.",
            )
        else:
            checks.ok("GD-3", f"protection plans in {p}", "foundational detection only")

    # --------------------------------------------------------------------------- the report
    with open(out_path, "w", encoding="utf-8") as stream:
        rep = Report(stream)

        rep.banner("GuardDuty - the Stage 15 evidence: detectors, plans, the delegation")
        rep.text(f"""generated : {context.utc_stamp()}
profiles  : {source}
region    : {context.REGION}
produced  : aws/guardduty.py   (index: aws/INDEX.md)

SECTIONS
  1. Which accounts were measured, and as whom
  2. Detectors and protection plans, per account
  3. The accounts nothing here is measuring
  4. CHECKS
  5. Calls that failed

HOW TO READ THIS FILE
  - "NOT BUILT YET" IS THE EXPECTED ANSWER UNTIL STAGE 15 RUNS - each such reading
    is a note, not a failure; it becomes a regression the moment the stage closes.
  - A MISSING ACCOUNT IS NOT A PASSING ACCOUNT - section 3 names what nothing here
    reached, GuardDuty's org configuration in Audit above all.
  - GD-3 READS RED BETWEEN STEP 1 AND THE END OF STEP 3 BY DESIGN: the plans
    arrive ON (step 0) and the switch-off is the work, so a red here during the
    sitting is the stage in progress, and the same red a week later is drift.

THIS FILE IS NOT VERSIONED (aws/output/ is in .gitignore) AND CONTAINS ACCOUNT IDS.
Do not copy one into a tracked file.""")

        # ==============================================================================
        rep.h1("1. Which accounts were measured, and as whom")
        rep.text("""A profile is an (account, permission set) pair; every awsds-* profile here resolves
to the infrastructure user. A `(failed)` row is a profile that did not authenticate,
never a compliant one.

""")
        rep.tabulate(
            ["PROFILE\tACCOUNT\tCALLER ARN"]
            + [f"{c.profile}\t{c.account or '-'}\t{c.arn or '(failed)'}" for c in callers]
        )

        # ==============================================================================
        rep.h1("2. Detectors and protection plans, per account")
        rep.tabulate(
            [
                "PROFILE\tDETECTOR\tSTATUS\tFEATURES (every plan DISABLED; "
                + ", ".join(FOUNDATIONAL)
                + " are foundational)"
            ]
            + [f"{p}\t{d}\t{s}\t{f}" for p, d, s, f in gd_rows]
        )
        rep.line()
        rep.line(f"delegated administrator (guardduty.amazonaws.com): {delegation}")
        rep.text("""
Delegating IS enabling (Stage 15 step 1): the registration is made from
Management, the org configuration from Audit - neither holds a profile, so this
file can only read the registration and each member's detector. Restate INV-09
in docs/AWS_STATE.md when the delegation lands, and re-run
./aws/org-trusted-access-services.py.""")

        # ==============================================================================
        rep.h1("3. The accounts nothing here is measuring")
        rep.text("""Read this BEFORE reading section 4 as a pass.

  - GuardDuty's ORG CONFIGURATION lives in Audit, which holds no CLI profile
    (D33/D34): auto-enable ALL and the per-plan NONE list are verified in the
    Audit console or CloudShell, not here. Section 2 reads only the members'
    detectors.
  - Management's own detector is outside every profile here (step 2a,
    decision 3); read it from its CloudShell.
  - Log Archive holds no profile either; its detector arrives via auto-enable
    and is visible only from Audit's Accounts table.
  - A Sandbox vended after unit 1 has no profile until one is added. A vend
    must arrive covered by auto-enable - re-run this script after each one
    (verification (i)'s residual). `Staging` is the renamed `Development` and
    is measured through awsds-infra-staging.""")

        # ==============================================================================
        rep.h1("4. CHECKS")
        rep.checks_table(checks)
        n_fail = checks.n_fail()
        rep.line()
        rep.line(f"{n_fail} check(s) FAILED.")
        rep.text("""
What the checks are, and where each comes from:
  GD-1  the delegation registered to Audit, ACTIVE (Stage 15 step 1)
  GD-2  a detector ENABLED in every measured account (step 2; 24 h propagation
        is the one excused window)
  GD-3  EVERY optional protection plan off, on every detector readable here
        (steps 0/3). They arrive ENABLED, so this is red mid-sitting by design -
        and if the trial-window option is ever taken instead (decision 1b), FLIP
        THIS CHECK rather than living with the red: a decision left only in
        prose is measured by nobody (Stage 4's VP-7 precedent)""")

        # ==============================================================================
        rep.h1("5. Calls that failed")
        failed_calls_epilogue(rep, errors)
        rep.line()
        rep.line("Regenerate with:  ./aws/guardduty.py")

    # ---------------------------------------------------------------------------------- run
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
