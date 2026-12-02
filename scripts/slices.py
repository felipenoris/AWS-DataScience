#!/usr/bin/env -S uv run --quiet
# slices.py - Stage 2 step 8. The teardown/rebuild tooling of D11, and the table behind it.
#
#   ./scripts/slices.py envs               the ENV values, and what each one acts on
#   ./scripts/slices.py list [<env>]        the layer table, whole or for one account folder
#   ./scripts/slices.py check               table vs. disk - runs inside `make check`
#   ./scripts/slices.py up   --env <env>    start the [D] slices, apply the [E] ones, by rank
#   ./scripts/slices.py down --env <env>    delete the Studio apps, then destroy [E] and stop [D],
#                                           by rank descending
#   ./scripts/slices.py status [--env <env>] what is up, the Studio apps, the portal's EMR
#                                           Serverless applications and OpenSearch Serverless
#                                           collections, and the burn: passive per hour, active
#                                           per unit of use
#
#   exit: 0 clean | 1 something failed | 2 a usage or refusal error
#
# The Makefile calls this and owns none of it, the same division step 9 established: `make`
# names the bundles, scripts do the work, and Stage 8 moves them into a pipeline by adding a
# .gitlab-ci.yml line rather than by rewriting anything.
#
# The refusals - 8.3's four, and the one Stage 4's first [D] row exposed:
#
#   1. never touch a [P] slice          layers.is_refused, per slice, reason printed
#   2. `down` with no ENV must fail     argparse `required=True` and the Makefile guard - two
#                                       independent guards, because this is the one whose
#                                       failure mode is "destroy everything"
#   3. production/pki/ never destroyed  layers.NEVER_DESTROY (D36), independent of its layer
#   4. bootstrap/ unreachable, both     layers.NEVER_ANY_TARGET_SLICE_NAMES - it holds its own
#      targets                          state (step 2.2)
#   5. a [D] slice is never destroyed   layers.is_refused on the layer. Nothing said this while
#      and never applied from here      nothing was [D], so a [D] row would have joined the
#                                       list `down` destroys - against D11 and conventions 5.1
#   6. ENV=production leaves the hub    the dormant hook skips `vpn` and `proxy` unless `--only`
#      alone (Stage 7 step 1.6)         names them (`make hub-up`/`hub-down` do). A `make down
#                                       ENV=production` that stopped the proxy would blackhole
#                                       every peer session's spoke; GitLab's session (`make
#                                       gitlab-up`/`gitlab-down`) is `--only tooling,egress,runners`
#   7. retired                          held the application and orchestration slices from `up`;
#                                       no account holds one since Stage 19 item 31
#   8. no pipeline profile applies a    layers.pipeline_refusal, when --profile names a deploy role:
#      sandbox/ slice                   CI never applies into the account people work in (2.4,
#                                       decision 18)
#   9. an [E] slice held from up        layers.HELD_FROM_UP, keyed (account, slice), while the [P]
#      until its [P] state exists       state it reads is unapplied (Stage 9 pass 6's compute, held
#                                       until 2026-10-23); the table is empty today. `down` is unaffected
#  10. no pipeline profile applies a    layers.pipeline_refusal, when --profile names a deploy role:
#      deployment target's slice        the leg deploys through the CI/CD CLI (Stage 19 item 31), and
#                                       every shared slice is the user's make up/down in every account
#                                       (Stage 8 decision 27, 2026-10-24)
#  11. the warehouse's compute is       layers.OPT_IN_BY_GROUP: `up` without --only raises
#      opt-in                           `warehouse-compute` only when --groups names `redshift`,
#                                       the group that creates its API endpoint. `down` is unaffected
#
# How it authenticates: AWS_PROFILE is set on each command, from backend.PROFILES or from --profile
# (Stage 8 step 4.4, the deploy runner's profiles), and no credential is ever exported into this
# process's environment. A borrowed session outlives the
# command that needed it and every later error names the wrong account (Lesson 25). --dry-run
# prints the exact commands and runs none of them, which is also how the Validation reads the
# plan instead of trusting the target list.

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from tfhygiene import backend, layers

LIVE = Path("terraform-live")
BOLD, RESET = "\033[1m", "\033[0m"
RED = "\033[31m"  # step 7.2's refusal


def announce(cmd: list, env_extra: dict | None = None) -> None:
    """The `$` line that names a command whole, so a reader can run it again by hand."""
    shown = " ".join(f"{k}={v}" for k, v in (env_extra or {}).items())
    print(f"  $ {shown + ' ' if shown else ''}{' '.join(cmd)}")


def run(cmd: list, env_extra: dict | None = None, dry: bool = False, capture: bool = False):
    """One subprocess, announced before it runs. Nothing in this file runs a command it does not
    print: `status` prints each of its reads beside the result instead (Read)."""
    announce(cmd, env_extra)
    if dry:
        return None
    env = dict(os.environ)
    env.update(env_extra or {})
    if capture:
        return subprocess.run(cmd, env=env, capture_output=True, text=True)
    return subprocess.run(cmd, env=env)


# `status` runs its reads concurrently, READ_WORKERS at a time: on 2026-11-22 its 27 reads took 32 s one
# at a time and 3.9 s on 16 threads, each read ~1 s, two thirds of it the round trips to us-west-2.
# A read still running after READ_TIMEOUT seconds is killed and reported UNREADABLE, so one that
# hangs cannot hold the run (Lesson 52).
READ_WORKERS = 16
READ_TIMEOUT = 120
TIMED_OUT = 124  # the exit status timeout(1) gives a command it kills


def captured(cmd: list, env_extra: dict) -> subprocess.CompletedProcess:
    """One read's subprocess, its output captured; killed at READ_TIMEOUT and returned as failed."""
    try:
        return subprocess.run(
            cmd,
            env={**os.environ, **env_extra},
            capture_output=True,
            text=True,
            timeout=READ_TIMEOUT,
        )
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(
            cmd, TIMED_OUT, "", f"no answer in {READ_TIMEOUT} s: killed (READ_TIMEOUT)"
        )


class Read:
    """One read `status` starts on its pool when the Read is made, and reports when it is taken.

    take() prints the `$` line and returns the result, so each line stands beside the result it
    produced and the report keeps its order, whatever order the reads finished in. `after`, as
    (read, wanted), holds this read until that one returns and runs it only when wanted(result) is
    true, and the report takes it only then. With no pool (--dry-run) nothing runs: take() prints
    the line and returns None, as run() does.
    """

    def __init__(
        self,
        pool: ThreadPoolExecutor | None,
        cmd: list,
        env_extra: dict,
        after: tuple | None = None,
    ):
        self.cmd, self.env_extra = cmd, env_extra
        if pool is None:
            self.future = None
        elif after is None:
            self.future = pool.submit(captured, cmd, env_extra)
        else:
            # The read it waits on was submitted first, so a worker took it before this one.
            self.future = pool.submit(self._after, *after)

    def _after(self, first: Read, wanted) -> subprocess.CompletedProcess | None:
        return captured(self.cmd, self.env_extra) if wanted(first.future.result()) else None

    def take(self) -> subprocess.CompletedProcess | None:
        announce(self.cmd, self.env_extra)
        return None if self.future is None else self.future.result()


def prepare(sl: layers.Slice, dry: bool, profile: str | None = None) -> bool:
    """The two generated files and `init`. Both generators read one table (step 2.6).

    A deploy role's profile runs on the deploy runner, whose AWS configuration holds none of
    backend.PROFILES, so its tfvars name the runner's own profile for the registry's state
    (`gen-tfvars.py --pipeline`, Stage 8 decision 14).
    """
    pipeline = ["--pipeline"] if profile in layers.deploy_profiles() else []
    for gen, flags in (("gen-tfvars.py", pipeline), ("gen-backend-hcl.py", [])):
        res = run([f"./scripts/{gen}", *flags, sl.account, sl.name], dry=dry, capture=True)
        if res is not None and res.returncode != 0:
            print(res.stderr.strip(), file=sys.stderr)
            return False
    reconfigure = backend.reconfigure_flag(sl.path, sl.account, sl.name)
    if reconfigure:
        print(
            f"  {sl.account}/{sl.name}: same bucket and key, other encryption settings - init -reconfigure"
        )
    res = run(
        [
            "terraform",
            f"-chdir={sl.path}",
            "init",
            "-backend-config=backend.hcl",
            "-input=false",
            *reconfigure,
        ],
        env_extra={"AWS_PROFILE": profile or backend.profile(sl.account)},
        dry=dry,
    )
    return dry or res.returncode == 0


# ------------------------------------------------------------------ the two dormant hooks
#
# [D] is "stop, never destroy" (D11). The rows are the two hub hosts (Stage 4's WireGuard
# `vpn/`, 6c's `proxy/`) and Stage 7's GitLab (`tooling/`, with its data volume) - conventions
# 5.1 names exactly those; everything else stateful is [P] by rule 2, since "stateful" is what
# makes a slice [D] *or* [P]. The hooks print what they did not do, because a hook that is
# silent when empty is indistinguishable from a hook that ran (Lesson 13).


def instance_name(env: str, slice_name: str) -> str:
    """The Name tag a [D] slice's host carries - derived from the row, never written twice.

    `sandbox`+`vpn` is `awsds-sandbox-vpn`, which is the contract Stage 4 step 1.1 writes into
    the module and `./aws/vpn.py` reads back. `production`+`tooling` is the one exception, read
    from layers.DORMANT_HOST_NAMES: the slice is `tooling/` (conventions 6) and the host is
    `awsds-prod-gitlab` (Stage 7 step 1.2, the contract ./aws/supplychain.py SC-1 reads).
    """
    override = layers.DORMANT_HOST_NAMES.get((env, slice_name))
    if override:
        return override
    return f"awsds-{backend.env_token(env)}-{slice_name}"


def instances_cmd(env: str, slice_name: str) -> list:
    """The read behind instance_states(): the [D] slice's hosts, by Name tag, with their state."""
    return [
        "aws",
        "ec2",
        "describe-instances",
        "--region",
        backend.REGION,
        "--filters",
        f"Name=tag:Name,Values={instance_name(env, slice_name)}",
        "Name=instance-state-name,Values=pending,running,stopping,stopped",
        "--query",
        "Reservations[].Instances[].[InstanceId,State.Name]",
        "--output",
        "text",
    ]


def instances_found(
    env: str, slice_name: str, res: subprocess.CompletedProcess | None
) -> list | None:
    """instances_cmd()'s result as [(instance id, power state)], or None when nothing was read."""
    if res is None:
        return None
    if res.returncode != 0:
        print(
            f"    FAILED to read instances tagged {instance_name(env, slice_name)}", file=sys.stderr
        )
        print(res.stderr.strip(), file=sys.stderr)
        return None
    return [tuple(ln.split("\t")) for ln in res.stdout.split("\n") if ln.strip()]


def instance_states(
    env: str, slice_name: str, dry: bool, profile: str | None = None
) -> list | None:
    """[(instance id, power state)] for one [D] slice, found by Name tag - or None.

    None means nothing was read, and the caller can tell the two causes apart because it
    passed `dry` itself: under --dry-run the command was printed and not run, otherwise the
    call failed and the error is already on stderr. A caller must never read None as
    "nothing is running" (Lesson 13) - `status` reports UNREADABLE for that reason, and its
    total is a floor rather than a measurement.
    """
    res = run(
        instances_cmd(env, slice_name),
        env_extra={"AWS_PROFILE": profile or backend.profile(env)},
        dry=dry,
        capture=True,
    )
    return instances_found(env, slice_name, res)


# ----------------------------------------------------------- the hub (6c steps 7.1 and 7.2)
#
# The hub is one account's pair of [D] hosts, and every other account's session depends on them.
# D38 gives the estate one way into the private network (the WireGuard host) and one way out (the
# Squid proxy), both in `production/networking`'s VPC. `make up` / `make down` act on one env and
# have no concept of that, so two things follow, and both are here rather than in a runbook
# (Lesson 5):
#
#   7.1  a Sandbox session must be able to start the two hub hosts without starting GitLab or
#        Production's [E] endpoints - hence `--only`, and `make hub-up` / `make hub-down`.
#   7.2  a spoke's `make up` must refuse while the PROXY is down, naming it. Left alone a stopped
#        proxy is a blackhole rather than an error: the apply succeeds, and every symptom
#        afterwards is a timeout that looks like a broken mirror or a broken package index. The
#        tunnel is reported beside it and never refuses: since D39 nothing a spoke applies, and
#        no session it opens, needs the private network (6g decision due 2).
HUB_ENV = "production"
HUB_SLICES = ("vpn", "proxy")
EGRESS_SLICE = "proxy"
# The two power states that say nothing about a host: a read that failed, and a read that
# --dry-run printed and did not run. Neither is a finding, and neither is "running".
UNREADABLE = "UNREADABLE"
NOT_RUN = "not run (--dry-run)"


def hub_state(dry: bool) -> list:
    """[(slice, name tag, id, power state)] for the two hub hosts, or [] when nothing could be read.

    A direct `describe-instances` rather than `./aws/vpn.py`, which step 7.2 names ("reads the
    hub hosts' state through ./aws/vpn.py"). `vpn.py` writes a full report and is what a person
    runs to find out why the tunnel is unhappy; this needs one boolean before an apply and must
    not turn `make up` into a report generator. The two agree because both find the host by the
    same Name tag, which is the contract `instance_name()` owns.
    """
    out = []
    for name in HUB_SLICES:
        states = instance_states(HUB_ENV, name, dry)
        tag = instance_name(HUB_ENV, name)
        if states is None:
            out.append((name, tag, "-", NOT_RUN if dry else UNREADABLE))
        elif not states:
            out.append((name, tag, "-", "absent"))
        else:
            out.append((name, tag, states[0][0], states[0][1]))
    return out


def refuse_if_hub_down(env: str, dry: bool, only: list | None = None) -> bool:
    """True to proceed. Every `up` checks the hub except the one that starts it.

    The hub's own env was exempt until Stage 7 step 1.6, when `make up ENV=production` stopped
    starting the hub (refusal 6): the runner it raises reaches the internet only through the
    proxy, so Production's `up` is a spoke's in this respect. The exemption is now `--only`
    naming a hub slice, which is `make hub-up` itself.

    UNREADABLE is not a refusal, and the asymmetry is deliberate: a spoke operator may hold no
    session on Production at all (the profiles are per account), so a failed read here would make
    a legitimate `make up ENV=sandbox` impossible for the person it is meant to protect. A read
    that fails is reported and waved through; a read that succeeds and says `stopped` stops the
    apply. The two nothings are told apart, and only one of them is a finding (Lesson 13).

    Under --dry-run the reads are printed and none runs, so the rows read `not run` and the
    refusal is not evaluated; UNREADABLE is reserved for a read that was attempted and failed.
    """
    if env == HUB_ENV and only and set(only) & set(HUB_SLICES):
        return True
    print(
        f"\n  {BOLD}the hub (step 7.2){RESET} - the private network's way in and the estate's way"
        " out, in another account:"
    )
    rows = hub_state(dry)
    unread = (UNREADABLE, NOT_RUN)
    stopped = [r for r in rows if r[0] == EGRESS_SLICE and r[3] not in ("running", *unread)]
    for slice_name, tag, iid, state in rows:
        if state in ("running", *unread):
            mark = ""
        elif slice_name == EGRESS_SLICE:
            mark = "  <-- this one"
        else:
            mark = "  (the private network only - no refusal, D39)"
        print(f"    {tag:<22} {state} {iid}{mark}")
    if not stopped:
        if any(r[3] == NOT_RUN for r in rows):
            print(
                "    NOT READ - --dry-run printed the reads above and ran none, so this refusal\n"
                "    is not evaluated."
            )
        elif any(r[3] == UNREADABLE for r in rows):
            print(
                "    NOT READ - no session on the hub account, so this refusal is waived rather\n"
                "    than failed. `make hub-up` from an identity that has one if a spoke misbehaves."
            )
        return True
    print(
        f"\n  {RED}REFUSED{RESET}: the proxy is not up, and a stopped proxy is a BLACKHOLE rather than\n"
        "  an error - this apply would succeed and every symptom afterwards would be a timeout.\n"
        "  Start it:  make hub-up",
        file=sys.stderr,
    )
    return False


def dormant_rows(env: str, only: list | None) -> tuple:
    """([D] rows this run acts on, [D] rows refusal 6 leaves alone), for one env.

    Refusal 6 (Stage 7 step 1.6): the hub pair is every other account's dependency, so
    `make up`/`make down ENV=production` leave it alone and say so. `make hub-up` and
    `make hub-down` reach it through `--only`, which narrows and never widens.
    """
    declared = [s for s in layers.for_env(env) if s.layer == layers.DORMANT]
    if only is not None:
        return [s for s in declared if s.name in only], []
    if env == HUB_ENV:
        return (
            [s for s in declared if s.name not in HUB_SLICES],
            [s for s in declared if s.name in HUB_SLICES],
        )
    return declared, []


def dormant(sl: layers.Slice, action: str, dry: bool, profile: str | None = None) -> bool:
    """Start or stop one [D] row's host; False when a read or the call failed.

    [D] is stop/start and never destroy (D11). Stage 4 step 1.3 gave this hook its body. The
    instance is found by Name tag, not by state file (instance_name above), with two
    consequences. It keeps working when the slice's state is empty: it finds nothing and says
    which of the two nothings it found. And it cannot destroy - the only mutating calls below
    are start-instances and stop-instances - so half of refusal 5 is structural rather than a
    check that could be forgotten; the other half is that `down` does not hand the slice to
    `terraform destroy` at all (layers.py).

    Every outcome is printed, including the ones that did nothing (Lesson 13). "No instance
    tagged X" and "already stopped" are different findings: the first means the slice was
    never applied or its host is gone, the second means the hook had nothing left to do.
    """
    profile = profile or backend.profile(sl.account)
    verb, wanted, ready = (
        ("start", "running", "stopped") if action == "up" else ("stop", "stopped", "running")
    )
    name = instance_name(sl.account, sl.name)
    found = instance_states(sl.account, sl.name, dry, profile)
    if found is None:
        if dry:  # the command above was printed and not run
            print(f"    would {verb} whatever is tagged {name} and currently {ready}")
            return True
        return False

    if not found:
        print(f"    no instance tagged {name} - {sl.path} is not applied, or its host is gone")
        return True

    todo = [i for i, st in found if st == ready]
    for i, st in found:
        if st == wanted:
            print(f"    {i} already {wanted}")
        elif st != ready:
            # pending or stopping: acting now races the transition, so it is reported.
            print(f"    {i} is {st} - transitional, left alone; re-run when it settles")
    if not todo:
        return True

    res = run(
        [
            "aws",
            "ec2",
            f"{verb}-instances",
            "--region",
            backend.REGION,
            "--instance-ids",
            *todo,
        ],
        env_extra={"AWS_PROFILE": profile},
        dry=dry,
        capture=True,
    )
    if res is not None and res.returncode != 0:
        print(f"    FAILED to {verb} {', '.join(todo)}", file=sys.stderr)
        print(res.stderr.strip(), file=sys.stderr)
        return False
    print(f"    {'stopped' if verb == 'stop' else 'started'} {', '.join(todo)}  ({name})")
    return True


def studio_apps(env: str, dry: bool) -> int:
    """Step 8.6's hook, and it guards its own obsolescence rather than passing quietly."""
    return (
        run(["./scripts/down-studio-apps.py", env], dry=dry) or subprocess.CompletedProcess([], 0)
    ).returncode


# ----------------------------------------------------------------------------- the targets


def cmd_list(args) -> int:
    rows = layers.for_env(args.env) if args.env else layers.all_slices()
    if not rows:
        print(f"no slice declared for env '{args.env}'. known: {', '.join(layers.environments())}")
        return 2
    print(f"{BOLD}rank  layer  slice{RESET}")
    for sl in rows:
        print(f"{sl.rank:>4}  [{sl.layer}]    {sl.path:<46} {sl.why}")
    print()
    for key, text in layers.LAYER_NAMES.items():
        n = len([s for s in rows if s.layer == key])
        print(f"  [{key}] {n:>2}  {text}")
    return 0


def cmd_envs(args) -> int:
    """The values ENV accepts, and what each one would actually act on.

    The list is read from the table `up` and `down` validate against, never typed into the
    Makefile. An account-folder list written out a second time goes stale on the first vend,
    in the copy nobody re-reads (Lesson 33), and this one would go stale silently, because no
    check reads `make help`.

    It prints the [D]/[E] counts beside each name, because the name on its own answers the
    wrong question. Three of the five folders hold nothing but [P] slices today, so `make
    down ENV=identity` is a target that correctly does nothing, and an operator who cannot
    tell that from a target that silently did nothing is reading the shape Lesson 13 warns
    about. The counts say which one they are about to get, before they type it.
    """
    print(
        f"{BOLD}ENV values{RESET} - the account folders of terraform-live/, "
        "declared in scripts/tfhygiene/layers.py:"
    )
    for env in layers.environments():
        rows = layers.for_env(env)
        acts = [
            f"{len([s for s in rows if s.layer == key])} [{key}]"
            for key in (layers.DORMANT, layers.EPHEMERAL)
            if any(s.layer == key for s in rows)
        ]
        why = ", ".join(acts) if acts else "only [P] - up and down are honest no-ops here"
        print(f"  {env:<17}{why}")
    print("\n  `./scripts/slices.py list <env>` for the slices behind one of these.")
    return 0


def cmd_check(args) -> int:
    """Table vs. disk, in both directions - the two-list shape of step 9.3."""
    failures = []

    on_disk = set(layers.slice_dirs_on_disk(LIVE))
    declared = {(s.account, s.name) for s in layers.SLICES}

    for account, name in sorted(on_disk - declared):
        failures.append(
            f"terraform-live/{account}/{name}/ holds .tf files and has NO ROW in "
            "scripts/tfhygiene/layers.py. `make down` would skip it in silence, which for an "
            "[E] slice is a bill. Add the row with its layer (step 8.1)."
        )
    for account, name in sorted(declared - on_disk):
        failures.append(
            f"layers.py declares {account}/{name} and there is no such slice on disk. "
            "A stale row makes the table stop being evidence."
        )
    for sl in layers.SLICES:
        if sl.account not in backend.PROFILES:
            failures.append(
                f"{sl.path}: account folder '{sl.account}' has no profile in backend.PROFILES, "
                "so up/down cannot reach it."
            )
        # The rank is read from layers.RANKS rather than stored per row, so it cannot
        # disagree with itself; what a check can still catch is a name that has no rank at
        # all, which raises rather than defaulting to the end of the order.
        if sl.name not in layers.RANKS:
            failures.append(
                f"{sl.path}: slice name '{sl.name}' has no entry in layers.RANKS. A new slice "
                "declares its dependency order deliberately, never by defaulting."
            )
        if sl.layer not in layers.LAYER_NAMES:
            failures.append(f"{sl.path}: unknown layer '{sl.layer}'.")
        # An interface endpoint bills by the hour and by the GB (docs/PRICING.md 3 and 7), so a
        # row declaring endpoints carries ENDPOINT_GB, and only such a row does.
        if (sl.endpoints > 0) != all(pair in sl.per_use for pair in layers.ENDPOINT_GB):
            failures.append(
                f"{sl.path}: endpoints={sl.endpoints} and per_use {sl.per_use} disagree: a row "
                "declaring interface endpoints carries per_use=ENDPOINT_GB, and only such a row."
            )
        # `status` prints every per_use rate in the active burn, so a unit UNIT_CLASS does not
        # call active would land in the wrong total.
        for _, unit in sl.per_use:
            if layers.UNIT_CLASS.get(unit) != layers.ACTIVE:
                failures.append(
                    f"{sl.path}: per_use unit '{unit}' is not one layers.UNIT_CLASS classes "
                    "active. An hourly rate goes in usd_per_hour; a new unit gets its row there, "
                    "with the docs/PRICING.md section that says how it bills."
                )

    print(f"{len(declared)} slice(s) declared, {len(on_disk)} on disk")
    if failures:
        for f in failures:
            print(f"  FAIL  {f}")
        print(f"\n{BOLD}slice layers: {len(failures)} FAILED{RESET}")
        return 1
    print("  every slice on disk declares a layer, and every row has a slice")
    return 0


def cmd_updown(args) -> int:
    action = args.action
    if args.env not in layers.environments():
        print(
            f"unknown env '{args.env}'. known: {', '.join(layers.environments())}",
            file=sys.stderr,
        )
        return 2

    take, skipped = layers.actionable(args.env, action)

    # `--only` (step 7.1) narrows and never widens: a slice this env refuses stays refused, and
    # the reason is still printed. A closed list rather than a filter that silently matches
    # nothing - an unknown name here would produce a run that does nothing and reports success,
    # which is the shape `optional_service_groups` was given a validation block for.
    only = None
    if getattr(args, "only", None):
        only = [s.strip() for s in args.only.split(",") if s.strip()]
        known = {sl.name for sl in layers.for_env(args.env)}
        unknown = [s for s in only if s not in known]
        if unknown:
            print(
                f"unknown slice(s) for env '{args.env}': {', '.join(unknown)}. "
                f"known: {', '.join(sorted(known))}",
                file=sys.stderr,
            )
            return 2
        take = [sl for sl in take if sl.name in only]
    elif action == "up":
        # Refusal 11: `--groups` is the Makefile's GROUPS, the same list it hands Terraform as
        # TF_VAR_optional_service_groups. `--only` above is explicit and skips this.
        groups = [g.strip() for g in (args.groups or "").split(",") if g.strip()]
        kept = []
        for sl in take:
            reason = layers.opt_in_refusal(sl.name, groups)
            if reason:
                skipped.append((sl, reason))
            else:
                kept.append(sl)
        take = kept

    # --profile (Stage 8 step 4.4): the deploy runner names the role it acts as, since its AWS
    # configuration holds the deploy roles' profiles and none of backend.PROFILES. Refusal 8 is read
    # before anything runs.
    profile = getattr(args, "profile", None)
    if profile:
        kept = []
        for sl in take:
            reason = layers.pipeline_refusal(sl.account, sl.name, profile)
            if reason:
                skipped.append((sl, reason))
            else:
                kept.append(sl)
        take = kept

    print(f"{BOLD}make {action} ENV={args.env}{RESET}")
    if only:
        print(f"  --only {','.join(only)} - every other slice in this env is untouched")
    if profile:
        print(f"  --profile {profile} - every command in this env runs as it")
    print(f"\n  refused ({len(skipped)}), and the reason is printed rather than implied:")
    for sl, reason in skipped:
        print(f"    - {sl.path}: {reason}")

    if action == "down":
        print("\n  studio apps (step 8.6):")
        if not take:
            # The hook needs an SSO session and this `down` does not. Running it anyway would
            # make a no-op `make down` fail on credentials, which is a target that reports a
            # problem it does not have. It rides on the session the destroy already needs.
            print("    skipped - nothing to destroy in this env, so this run opens no session")
        elif profile in layers.deploy_profiles():
            # Refusal 8 keeps a deploy profile in the Workloads accounts, where the OU's
            # DenyInteractiveSageMakerSurface refuses CreateDomain and CreateApp, and the hook signs
            # in with backend.PROFILES, which the deploy runner does not hold (pipeline #68,
            # 2026-10-24).
            print(
                "    skipped - a deploy profile acts in a Workloads account, which runs no Studio app"
            )
        elif studio_apps(args.env, args.dry_run) != 0:
            return 1

    # The hub check goes before the first start and the first apply (step 7.2), because a
    # refusal after either would leave the env half-raised, which is worse than not starting.
    if action == "up" and not refuse_if_hub_down(args.env, args.dry_run, only):
        return 1

    # One sequence for both layers: the [D] rows and the [E] rows, ascending by rank on `up` and
    # descending on `down`, so a host starts and stops where its rank puts it among the applies
    # and the destroys, never as a block on one side of them. The rank is the only order
    # (Lesson 5), and layers.RANKS says what each one buys: `vpn` 40 and `proxy` 41 under every
    # [E] slice, so a run holding both starts the tunnel first and stops it last, the route an
    # operator on the monitored profile reaches AWS by (D39: a route, never a policy); `tooling`
    # 52 over `egress` 50 and under `runners` 57, so GitLab's host starts after the `ssm`
    # endpoint its agent registers through exists and before the runners that wait for its
    # sign-in page, and stops before that endpoint is destroyed.
    hosts, left = dormant_rows(args.env, only)
    verb, done = ("start", "started") if action == "up" else ("stop", "stopped")
    print(
        "\n  dormant [D] (step 8.2): "
        + (
            f"{len(hosts)} to {verb}, each where its rank falls among the [E] slices below"
            if hosts
            else f"none declared in {args.env} - nothing to {verb}"
        )
    )
    for s in left:
        print(
            f"    {s.path}: refusal 6 - the hub is not {done} by ENV={args.env};"
            f" `make hub-{action}` is its target"
        )

    sequence = sorted(
        [*hosts, *take], key=lambda s: (s.rank, s.account, s.name), reverse=(action == "down")
    )
    print(
        f"\n  [D] hosts and [E] slices ({len(sequence)}), in"
        f" {'reverse ' if action == 'down' else ''}dependency order:"
    )
    if not sequence:
        print("    none - every slice in this env is refused above, so this target is a NO-OP.")

    def halt(i: int, what: str) -> int:
        # What was not done is printed beside what failed (Lesson 13). A [D] host left running
        # by a failed `down` is on purpose: the fix may need the private network, or the
        # monitored profile's route to AWS, and a stop would close both.
        rest = ", ".join(s.path for s in sequence[i + 1 :]) or "none"
        print(
            f"\n  HALTED at {sequence[i].path}: {what}. The rows after it are untouched: {rest}."
            f"\n  Re-run `make {action}` once it is fixed.",
            file=sys.stderr,
        )
        return 1

    for i, sl in enumerate(sequence):
        if sl.layer == layers.DORMANT:
            print(f"\n  --- {sl.path}  [D] {verb}")
            if not dormant(sl, action, args.dry_run, profile):
                return halt(i, f"its host was not {done}")
            continue
        print(f"\n  --- {sl.path}  [E] {'destroy' if action == 'down' else 'apply'}")
        if not prepare(sl, args.dry_run, profile):
            return halt(i, "init failed")
        # -input=false makes an unset variable an immediate error, not a prompt that waits on stdin
        # holding the state lock (Lesson 47). The approval is a separate prompt that only
        # -auto-approve skips, so without AUTO apply and destroy still ask for a yes. The Terraform
        # 1.15.8 source says so; its apply documentation says -input=false fails the run instead.
        cmd = [
            "terraform",
            f"-chdir={sl.path}",
            "destroy" if action == "down" else "apply",
            "-input=false",
        ]
        if args.auto_approve:
            cmd.append("-auto-approve")
        res = run(
            cmd, env_extra={"AWS_PROFILE": profile or backend.profile(sl.account)}, dry=args.dry_run
        )
        if res is not None and res.returncode != 0:
            return halt(i, f"terraform {cmd[2]} failed above")
    return 0


# ------------------------------------------------------------------ an [E] slice's state, for `status`
#
# `status` reads an [E] slice's state object straight from its S3 backend, at the bucket and key
# backend.hcl is written from (gen-backend-hcl.py), with no generated file, no `terraform init` and
# no `terraform show`. On 2026-11-22 those two took 5.7 s and 5.0 s per slice, 97 of the 118 s the
# run took, and `show` loads the provider's schema only to print the values the object already holds.
# STATE_FORMAT is the state file format Terraform has written since 0.12, the one state_tree() reads.
STATE_FORMAT = 4


def state_uri(sl: layers.Slice) -> str:
    v = backend.backend_values(sl.account, sl.name)
    return f"s3://{v['bucket']}/{v['key']}"


def state_object(sl: layers.Slice) -> list:
    """The read of one [E] slice's state: its object in the backend, printed whole to stdout."""
    return ["aws", "s3", "cp", state_uri(sl), "-", "--region", backend.REGION, "--only-show-errors"]


def state_tree(sl: layers.Slice, res: subprocess.CompletedProcess | None) -> dict | None:
    """One [E] slice's state in the shape of `terraform show -json`'s root module, or None.

    Each resource in the object lists one entry per object, the current one and any deposed, which
    is what `show -json` prints one resource for, so managed_resources() and interface_endpoints()
    count the same. A module's resources become one child of the root whatever their depth: the
    counts sum over the tree, and only the optional hosts read the root's own addresses.

    None is a read that did not run, under --dry-run, or one that failed, its reason on stderr. A
    missing object fails, where `terraform show` read it as an empty state: a moved key or a slice
    never applied is not a slice that is down (Lesson 62).
    """
    if res is None:
        return None
    doc, reason = None, res.stderr.strip() or f"exit status {res.returncode}"
    if res.returncode == 0:
        try:
            doc = json.loads(res.stdout)
        except ValueError as e:
            reason = f"not JSON: {e}"
        else:
            version = doc.get("version") if isinstance(doc, dict) else None
            if version != STATE_FORMAT:
                doc = None
                reason = f"state format {version!r}, and state_tree() reads {STATE_FORMAT}"
    if doc is None:
        print(f"    FAILED to read the state object {state_uri(sl)}", file=sys.stderr)
        print(reason, file=sys.stderr)
        return None
    root, modules = [], {}
    for r in doc.get("resources", []):
        entries = [
            {
                "mode": r.get("mode"),
                "type": r.get("type"),
                "name": r.get("name"),
                "values": i.get("attributes") or {},
            }
            for i in r.get("instances", [])
        ]
        if r.get("module"):
            modules.setdefault(r["module"], []).extend(entries)
        else:
            root.extend(entries)
    return {"resources": root, "child_modules": [{"resources": m} for m in modules.values()]}


def managed_resources(module: dict) -> int:
    """Deployed resources in a state tree, recursively and managed-only.

    Counting `len(child_modules)` counts one per module rather than one per resource: a
    sandbox/egress/ holding a NAT, an EIP, two routes and twelve endpoints reported
    "2 resource(s)", one remote-state data source plus the single module (measured
    2026-08-16). The burn is unaffected, since it comes from the layers.py table, but the
    line that reports what is running was understated by an order of magnitude.

    Managed-only is the other half: a data source is something the slice reads, never
    something it created, so a state holding nothing else is `down` - and `up` is derived
    from this count.
    """
    n = sum(1 for r in module.get("resources", []) if r.get("mode") == "managed")
    return n + sum(managed_resources(c) for c in module.get("child_modules", []))


def interface_endpoints(module: dict) -> tuple[int, int]:
    """The interface endpoints in a state tree, recursively, and the Availability Zones they sit in.

    An interface endpoint bills per AZ, one subnet each (docs/PRICING.md 3 and 7); a gateway
    endpoint bills nothing and is not counted.
    """
    found = [
        r.get("values") or {}
        for r in module.get("resources", [])
        if r.get("mode") == "managed"
        and r.get("type") == "aws_vpc_endpoint"
        and (r.get("values") or {}).get("vpc_endpoint_type") == "Interface"
    ]
    n, azs = len(found), sum(len(v.get("subnet_ids") or ()) for v in found)
    for child in module.get("child_modules", []):
        cn, cazs = interface_endpoints(child)
        n, azs = n + cn, azs + cazs
    return n, azs


# --------------------------------------------------------------- the Studio apps, for `status`
#
# A Studio app is started from the portal by a person, so no slice holds it and `terraform show`
# never counts it: on 2026-11-18 a JupyterLab space billed 0.050 USD/h while `make status` read
# 0.0000 (6d 2.7 step 5's log). `status` reads the apps from the API in every account it covers,
# prices each from the table below and adds it to the passive burn. Deleting them stays `make
# down`'s, through down-studio-apps.py.
#
# The statuses that bill, with the word `status` prints: Pending and InService, and Deleting until
# the delete finishes, which is why down-studio-apps.py waits on it. Failed and Deleted bill nothing.
#
# The time an app bills from. `CreationTime` is the first CreateApp under the app's ARN (domain,
# space, type, name): an app created again within 24 hours of its last shutdown counts as an update
# and keeps it (the DescribeApp reference), across a space deleted and made again under the same
# name too (SUP-229). The space's own creation bounds that second case; a restart inside one space
# is dated by CloudTrail's CreateApp alone, so the spend printed is an upper bound.
BILLING_APP_STATUSES = {"Pending": "pending", "InService": "UP", "Deleting": "deleting"}

# USD per hour by app type and instance type: the measured us-west-2 rows "SageMaker Studio
# JupyterLab / CodeEditor" of docs/PRICING.md 3 and 8 (Lesson 6), billed per HOUR the app runs,
# used or not, so passive (layers.UNIT_CLASS). An app on a pair with no row prints "rate
# unmeasured" and makes the passive total a floor: a guessed rate is a reasoned price.
STUDIO_APP_USD_PER_HOUR = {
    (app_type, instance): usd
    for app_type in ("JupyterLab", "CodeEditor")
    for instance, usd in (
        ("ml.t3.medium", 0.050),
        ("ml.t3.large", 0.100),  # measured 2026-09-07
        ("ml.m5.large", 0.115),  # measured 2026-09-07
        ("ml.t3.xlarge", 0.200),  # measured 2026-09-11
    )
}

# The space volume row of docs/PRICING.md 8: a space bills its EBS volume at rest, app stopped.
SPACE_VOLUME_USD_PER_GB_MONTH = 0.112


LIST_APPS = ["aws", "sagemaker", "list-apps", "--region", backend.REGION, "--output", "json"]
LIST_SPACES = ["aws", "sagemaker", "list-spaces", "--region", backend.REGION, "--output", "json"]


def billing_apps(res: subprocess.CompletedProcess | None) -> list | None:
    """The apps whose status bills in one LIST_APPS result, or None when it did not run or failed."""
    if res is None or res.returncode != 0:
        return None
    apps = json.loads(res.stdout or "{}").get("Apps", [])
    return [a for a in apps if a.get("Status") in BILLING_APP_STATUSES]


def studio_apps_billing(env: str, res: subprocess.CompletedProcess | None) -> list | None:
    """[app] for every app in one account whose status bills, or None when nothing was read.

    One `list-apps` with no domain filter answers for every domain in the account, the
    blueprint's and the Tooling's alike. None follows instance_states()'s rule: it is never
    read as "no app is running" (Lesson 13).
    """
    if res is not None and res.returncode != 0:
        print(f"    FAILED to list the Studio apps in {env}", file=sys.stderr)
        print(res.stderr.strip(), file=sys.stderr)
    return billing_apps(res)


def studio_spaces_created(env: str, res: subprocess.CompletedProcess | None) -> dict | None:
    """{(domain id, space name): creation time} for every space in one account, or None.

    One `list-spaces` with no domain filter answers for every domain, as `list-apps` does. None
    leaves each app's line on its own CreationTime, the wider bound, and never reads as "no space".
    """
    if res is None:
        return None
    if res.returncode != 0:
        print(f"    FAILED to list the Studio spaces in {env}", file=sys.stderr)
        print(res.stderr.strip(), file=sys.stderr)
        return None
    spaces = json.loads(res.stdout or "{}").get("Spaces", [])
    return {
        (s["DomainId"], s["SpaceName"]): datetime.fromisoformat(s["CreationTime"]).astimezone(
            timezone.utc
        )
        for s in spaces
        if s.get("CreationTime")
    }


def print_studio_app(env: str, app: dict, now: datetime, spaces: dict | None) -> float | None:
    """One app's line; returns its hourly rate, or None when docs/PRICING.md holds no row for it."""
    instance = app.get("ResourceSpec", {}).get("InstanceType", "-")
    rate = STUDIO_APP_USD_PER_HOUR.get((app["AppType"], instance))
    owner = app.get("SpaceName") or app.get("UserProfileName", "-")
    since = datetime.fromisoformat(app["CreationTime"]).astimezone(timezone.utc)
    space_created = (spaces or {}).get((app.get("DomainId"), app.get("SpaceName")))
    if space_created is not None and space_created > since:
        since = space_created
    cls = layers.UNIT_CLASS[layers.HOUR]
    if rate is None:
        cost = f"{cls}, rate unmeasured"
    else:
        # The app bills from its start, Pending included; `since` is no later than that start.
        so_far = rate * (now - since).total_seconds() / 3600
        cost = f"{cls} {rate:.4f} USD/h, at most {so_far:.2f} USD so far"
    label = f"studio/{env}/{owner}"
    print(
        f"  {label:<40} {BILLING_APP_STATUSES[app['Status']]:<7} {app['AppType']} {instance}"
        f"   {cost}   since {since:%Y-%m-%d %H:%M} UTC, domain {app['DomainId']}"
    )
    return rate


# ------------------------------------------------- the portal's standing resources, for `status`
#
# A project member deploys an EMR Serverless application or a knowledge base's OpenSearch
# Serverless collection from the portal (docs/SMUS.md §Resource blueprints). No slice declares
# either, so `terraform show` never counts one, and `make down` deletes neither: each belongs to
# the project that deployed it. `status` lists the ones that can bill in every account it covers.
# Neither is priced: a started application holds at least one kernel worker until its autoStop,
# and a classic collection one OCU or more from its creation, each billed per HOUR whether used or
# not, so passive; no listing gives those counts, so each one makes the passive total a floor
# (docs/PRICING.md 5, docs/SMUS.md's EmrServerless row, Lesson 6). An application's session
# workers bill by use on top, per vCPU-hour and GB-hour, and are not printed.
#
# The states that can bill: an application while it starts, runs or stops; a collection in every
# state but the two below.
EMR_SERVERLESS_BILLING_STATES = ("STARTING", "STARTED", "STOPPING")
AOSS_IDLE_STATUSES = ("DELETING", "FAILED")
LIST_EMR_SERVERLESS = [
    "aws",
    "emr-serverless",
    "list-applications",
    "--states",
    *EMR_SERVERLESS_BILLING_STATES,
    "--region",
    backend.REGION,
    "--output",
    "json",
]
LIST_AOSS = [
    "aws",
    "opensearchserverless",
    "list-collections",
    "--region",
    backend.REGION,
    "--output",
    "json",
]


def portal_listing(
    env: str, res: subprocess.CompletedProcess | None, what: str, key: str
) -> list | None:
    """The items of one listing in one account, or None when it was not read (Lesson 13)."""
    if res is None:
        return None
    if res.returncode != 0:
        print(f"    FAILED to list the {what} in {env}", file=sys.stderr)
        print(res.stderr.strip(), file=sys.stderr)
        return None
    return json.loads(res.stdout or "{}").get(key, [])


def utc_minute(stamp: str) -> str:
    """An API timestamp as `YYYY-MM-DD HH:MM UTC`, or as given when it does not parse."""
    try:
        return f"{datetime.fromisoformat(stamp).astimezone(timezone.utc):%Y-%m-%d %H:%M} UTC"
    except ValueError:
        return stamp


def portal_standing(env: str, emr: Read, aoss: Read) -> list | None:
    """[(label, state, detail)] for the portal resources that can bill in one account."""
    apps = portal_listing(env, emr.take(), "EMR Serverless applications", "applications")
    collections = portal_listing(
        env, aoss.take(), "OpenSearch Serverless collections", "collectionSummaries"
    )
    if apps is None or collections is None:
        return None
    return [
        (
            f"emr-serverless/{env}/{a.get('name') or a.get('id', '?')}",
            a.get("state", "?"),
            f"{a.get('type', '?')} application {a.get('id', '?')},"
            f" since {utc_minute(a.get('updatedAt', '?'))}",
        )
        for a in apps
    ] + [
        (f"aoss/{env}/{c.get('name', '?')}", c.get("status", "?"), f"collection {c.get('id', '?')}")
        for c in collections
        if c.get("status") not in AOSS_IDLE_STATUSES
    ]


def charges(hourly: float, per_use: tuple) -> str:
    """One line's rates, each beside its class from layers.UNIT_CLASS: the hourly, then per use."""
    return ", ".join(
        [f"{layers.UNIT_CLASS[layers.HOUR]} {hourly:.4f} USD/{layers.HOUR}"]
        + [f"{layers.UNIT_CLASS[unit]} {usd:.4f} USD/{unit}" for usd, unit in per_use]
    )


def print_burn(passive: float, active: dict) -> None:
    """The two totals: the passive burn per hour, and each active rate with the slices billing it.

    An active rate is per unit of use and the same wherever the use lands, so several slices
    billing one rate print it once, never a sum. With nothing up both totals read USD 0.0000.
    """
    print(
        f"\n  passive burn: {f'USD {passive:.4f}/h':<24}  billed while a resource is up, used or not"
    )
    lead = "  active burn: "
    if not active:
        print(f"{lead} {'USD 0.0000':<24}  nothing up bills by use")
    for (usd, unit), names in sorted(active.items(), key=lambda kv: -kv[0][0]):
        print(f"{lead} {f'USD {usd:.4f}/{unit}':<24}  {', '.join(names)}")
        lead = " " * len(lead)
    if active:
        print(f"{lead} billed only while used, nothing when nobody uses it")
    print("  rates: docs/PRICING.md 3, 5, 7 and 8, static; classes: layers.UNIT_CLASS")


def cmd_status(args) -> int:
    """What is up, and the burn by class - static rates, never a live pricing call (8.4)."""
    envs = [args.env] if args.env else layers.environments()
    metered = [
        s for e in envs for s in layers.for_env(e) if s.layer in (layers.DORMANT, layers.EPHEMERAL)
    ]

    print(f"{BOLD}status{RESET}  env(s): {', '.join(envs)}")
    if not metered:
        # Not "0.00 USD/h". "Nothing is declared" and "everything is down" are different
        # answers, and a status command that prints one for the other is Lesson 13 (see 8.4).
        print("\n  no [D] or [E] slice is DECLARED in this repository, so there is nothing")
        print("  hourly to be up. This is Stage 2: every slice on disk is [P]. The first")
        print("  metered slice is Stage 3's egress/, and it declares its own usd_per_hour")
        print("  in scripts/tfhygiene/layers.py from docs/PRICING.md 3.")
        print_burn(0.0, {})
        print("  both zero because the set is empty, not because it was read")
        return 0

    pool = ThreadPoolExecutor(max_workers=READ_WORKERS)
    try:
        return status_report(args, envs, metered, None if args.dry_run else pool)
    finally:
        pool.shutdown(cancel_futures=True)


def status_report(args, envs: list, metered: list, pool: ThreadPoolExecutor | None) -> int:
    """cmd_status's lines and totals. Every read starts here, before the first line is printed,
    and each is taken below in the order it is reported (Read)."""
    env_extra = {env: {"AWS_PROFILE": backend.profile(env)} for env in envs}
    slice_reads = [
        Read(
            pool,
            instances_cmd(sl.account, sl.name) if sl.layer == layers.DORMANT else state_object(sl),
            env_extra[sl.account],
        )
        for sl in metered
    ]
    app_reads = {env: Read(pool, LIST_APPS, env_extra[env]) for env in envs}
    # The spaces date an account's apps, so they are listed only where an app bills.
    space_reads = {
        env: Read(pool, LIST_SPACES, env_extra[env], after=(app_reads[env], billing_apps))
        for env in envs
    }
    portal_reads = {
        env: (
            Read(pool, LIST_EMR_SERVERLESS, env_extra[env]),
            Read(pool, LIST_AOSS, env_extra[env]),
        )
        for env in envs
    }

    # The passive burn adds every hourly rate of what is up. `active` maps each (USD, unit) pair
    # of a slice that is up to the slices billing it (layers.Slice.per_use).
    passive, unreadable = 0.0, 0
    active: dict[tuple[float, str], list[str]] = {}
    for sl, read in zip(metered, slice_reads):
        # A [D] slice is not measured by its state. The state holds the instance whether it is
        # running or stopped, which is what [D] means, so counting resources would add 0.0042/h to
        # the passive burn forever and the 0.0000/h reading Stage 3 closed on could never come
        # back. What is metered by the hour here is the power state, so it is read from EC2 by
        # the same Name tag the dormant hook uses.
        if sl.layer == layers.DORMANT:
            found = instances_found(sl.account, sl.name, read.take())
            if found is None:
                if args.dry_run:
                    continue
                print(f"  {sl.path:<40} UNREADABLE")
                unreadable += 1
                continue
            running = [i for i, st in found if st in ("running", "pending")]
            rate, per_use = (sl.usd_per_hour, sl.per_use) if running else (0.0, ())
            passive += rate
            for pair in per_use:
                active.setdefault(pair, []).append(f"{sl.account}/{sl.name}")
            state = "UP" if running else ("stopped" if found else "absent")
            print(
                f"  {sl.path:<40} {state:<7} {len(found):>3} instance(s)   {charges(rate, per_use)}"
            )
            continue
        state = state_tree(sl, read.take())
        if state is None:
            if args.dry_run:
                continue
            print(f"  {sl.path:<40} UNREADABLE")
            unreadable += 1
            continue
        n = managed_resources(state)
        up = n > 0
        # An optional host bills only when the state holds it, which is the apply having asked for
        # it (layers.Slice.optional_hosts): the build runner on `make gitlab-up BUILD=1`.
        held = [
            f"{r['type']}.{r['name']}"
            for r in state.get("resources", [])
            if r.get("mode") == "managed"
        ]
        rate = sl.usd_per_hour + sum(usd * held.count(addr) for addr, usd in sl.optional_hosts)
        with_hosts = ", ".join(addr for addr, _ in sl.optional_hosts if addr in held)
        # The interface endpoints: an up slice's from its state, per AZ, optional groups included;
        # a down slice's from the row (layers.Slice.endpoints), the rate `up` would start.
        endpoints, azs = interface_endpoints(state)
        rate += layers.ENDPOINT_HOUR * (azs if up else sl.endpoints)
        # A state holding interface endpoints bills their GB too, whatever its row declares.
        per_use = sl.per_use
        if up and endpoints:
            per_use += tuple(pair for pair in layers.ENDPOINT_GB if pair not in per_use)
        counted = ""
        if up and (endpoints or sl.endpoints):
            counted = f"   {endpoints} interface endpoint(s)" + (
                f" in {azs} AZ placement(s)" if azs != endpoints else ""
            )
        if up:
            passive += rate
            for pair in per_use:
                active.setdefault(pair, []).append(f"{sl.account}/{sl.name}")
        print(
            f"  {sl.path:<40} {'UP' if up else 'down':<5} {n:>3} resource(s)"
            f"   {charges(rate, per_use)}"
            + (f"   with {with_hosts}" if with_hosts else "")
            + counted
        )

    # The Studio apps, which no slice holds (BILLING_APP_STATUSES above).
    now = datetime.now(timezone.utc)
    quiet, unmeasured, apps_read = [], 0, False
    for env in envs:
        apps = studio_apps_billing(env, app_reads[env].take())
        if apps is None:
            if args.dry_run:
                continue
            print(f"  {'studio/' + env:<40} UNREADABLE")
            unreadable += 1
            continue
        apps_read = True
        if not apps:
            quiet.append(env)
        spaces = studio_spaces_created(env, space_reads[env].take()) if apps else {}
        for app in apps:
            rate = print_studio_app(env, app, now, spaces)
            if rate is None:
                unmeasured += 1
            else:
                passive += rate
    if quiet:
        print(f"  no Studio app billing in {', '.join(quiet)}")

    # The portal's standing resources, which no slice holds either (EMR_SERVERLESS_BILLING_STATES).
    portal_quiet, unpriced = [], 0
    for env in envs:
        standing = portal_standing(env, *portal_reads[env])
        if standing is None:
            if args.dry_run:
                continue
            print(f"  {'portal/' + env:<40} UNREADABLE")
            unreadable += 1
            continue
        if not standing:
            portal_quiet.append(env)
        for label, state, detail in standing:
            print(
                f"  {label:<40} {state:<7} {detail}"
                f"   {layers.UNIT_CLASS[layers.HOUR]}, rate unmeasured"
            )
        unpriced += len(standing)
    if portal_quiet:
        print(
            "  no EMR Serverless application started and no OpenSearch Serverless collection in "
            + ", ".join(portal_quiet)
        )

    print_burn(passive, active)
    monthly = f"{layers.UNIT_CLASS[layers.GB_MONTH]}, monthly"
    if any(s.layer == layers.DORMANT for s in metered):
        # 0.0000/h is not "free" once a [D] slice exists. A stopped host keeps its EBS volume
        # and its [P] Elastic IP, both billed monthly, so the passive burn, an hourly total, is
        # silent about them by construction.
        print(f"  {monthly}: a stopped [D] host still bills its EBS volume and its [P] Elastic IP,")
        print("  the floor lines of docs/plan/cost-model.md.")
    if apps_read:
        print(
            f"  {monthly}: a space bills its volume with its app stopped,"
            f" {SPACE_VOLUME_USD_PER_GB_MONTH} USD per GB-month"
        )
        print("  (docs/PRICING.md 8).")
    if unmeasured:
        print(
            f"  {unmeasured} Studio app(s) on a rate docs/PRICING.md has not measured"
            " - the passive burn is a floor"
        )
    if unpriced:
        print(
            f"  {unpriced} portal resource(s) that no listing prices - the passive burn is a floor:"
            " an application bills\n  its started workers, a classic collection at least one"
            " OCU at 0.24 USD/h (docs/PRICING.md 5)"
        )
    if unreadable:
        # A slice or an account that could not be read is not one where nothing runs.
        print(
            f"  {unreadable} reading(s) UNREADABLE - neither total is a measurement: the passive"
            " burn is a floor,\n  and an active rate may be missing"
        )
        return 1
    return 0


def main(argv: list) -> int:
    os.chdir(Path(__file__).resolve().parents[1])

    ap = argparse.ArgumentParser(prog="slices.py", description="Stage 2 step 8 - D11 lifecycle")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("list")
    p.add_argument("env", nargs="?")
    p.set_defaults(fn=cmd_list)

    sub.add_parser("envs").set_defaults(fn=cmd_envs)

    sub.add_parser("check").set_defaults(fn=cmd_check)

    for action in ("up", "down"):
        p = sub.add_parser(action)
        # Refusal 2, first of its two guards: no default, no "all". `make down` with no ENV
        # must fail rather than mean everything.
        p.add_argument("--env", required=True)
        p.add_argument("--auto-approve", action="store_true")
        p.add_argument("--dry-run", action="store_true")
        p.add_argument(
            "--only",
            help="comma-separated slice names to act on, instead of the whole env (6c step 7.1). "
            "Narrows only: a slice this env refuses stays refused. `make hub-up` is "
            "`up --env production --only vpn,proxy`; `make gitlab-up` is "
            "`up --env production --only tooling,egress,runners` (Stage 7 step 1.6).",
        )
        p.add_argument(
            "--profile",
            help="the AWS profile every command in this env runs as, instead of backend.PROFILES' "
            "(Stage 8 step 4.4): the deploy runner's profiles are its deploy roles. A deploy-role "
            "profile meets refusal 8 in an Interactive account.",
        )
        if action == "up":
            p.add_argument(
                "--groups",
                help="comma-separated optional endpoint groups, the Makefile's GROUPS: a slice in "
                "layers.OPT_IN_BY_GROUP is raised only when its group is named (refusal 11). "
                "Ignored with --only.",
            )
        p.set_defaults(fn=cmd_updown, action=action)
    p = sub.add_parser("status")
    p.add_argument("--env")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(fn=cmd_status)

    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
