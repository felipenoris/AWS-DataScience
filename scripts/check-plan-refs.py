#!/usr/bin/env -S uv run --quiet
# check-plan-refs.py - the plan's stable identifiers and relative links still resolve.
#
#   run:      ./scripts/check-plan-refs.py
#   reads:    *.md across the repository. No AWS session, no side effect.
#   exit:     0 clean | 1 at least one broken reference
#
# `make check` runs it, and `make check-docs` runs it alone. iter_md_files skips the untracked
# copies of this repository under `.terraform/` and `.claude/`. The account-count scan cannot
# tell a dated measurement phrased as an account count from a count that goes stale, so prose
# names the set instead.

from __future__ import annotations

import os
import re
import sys
from glob import glob
from pathlib import Path

from repohygiene.markdown import (
    d_references,
    int_references,
    iter_md_files,
    relative_links,
    strip_mention_spans,
)

# Every prose file the plan owns, the root docs included. docs/AWS_SUPPLEMENT.md and
# docs/REFERENCES.md are left out: their account counts are dated measurements and quoted vendor text.
PROSE_FIXED = [
    "docs/GENERAL_PLAN.md",
    "CLAUDE.md",
    "AGENTS.md",
    "README.md",
    "docs/ORGANIZATION.md",
    "docs/GLOSSARY.md",
    "docs/PRICING.md",
    "docs/AWS_STATE.md",
    "docs/NETWORK.md",
    "docs/GOVERNANCE.md",
    "docs/SMUS.md",
    "docs/SESSIONS.md",
    "aws/INDEX.md",
]

STALE_SECTION_RE = re.compile(r"§4\.4|\brows? \d+")
GENERAL_PLAN_PTR_RE = r"`?GENERAL_PLAN\.md`?\s+(§|D[0-9]|Stage |row |item )"
ACCOUNT_COUNT_RE = re.compile(
    r"\b(ten|nine|eight|seven|six|five|four|three)"
    r"\s+(accounts|governed accounts|member accounts|state buckets)\b"
    r"|\b(1[0-9]|[3-9])\s+(accounts|governed accounts)\b",
    re.IGNORECASE,
)
ACCOUNT_COUNT_EXCLUDE_RE = re.compile(r"quota|limit|Service Quotas", re.IGNORECASE)

# Bytes, per core file. The budget forces the CLAUDE.md / GENERAL_PLAN.md split: a core file that
# may grow without limit stops being a routing map and becomes the narrative it should point at.
# Each ceiling is set by the user; re-read one when a file's growth is narrative rather than state.
# The two indexes carry no status: a row that grows is a second copy of a stage file's `Status` row
# or of a stage log's headings.
SIZE_BUDGET = {
    "CLAUDE.md": 75000,
    "docs/GENERAL_PLAN.md": 40000,
    "docs/plan/stages/INDEX.md": 25000,
    "docs/log/INDEX.md": 35000,
}

# Bytes, per section of a core file. A section runs from its heading to the next heading of the same
# level or above. CLAUDE.md's Current position holds one line of state per open stage; what a sitting
# ran belongs in the stage file's `Status` row and in the stage log.
SECTION_BUDGET = {("CLAUDE.md", "### Current position"): 12000}


def section_size(path: Path, heading: str) -> int | None:
    """Bytes of the section of ``path`` opened by ``heading``, or None when the heading is absent."""
    level = len(heading) - len(heading.lstrip("#"))
    size = None
    for line in path.read_text(encoding="utf-8").splitlines(keepends=True):
        if size is None:
            if line.rstrip("\n") == heading:
                size = len(line.encode("utf-8"))
            continue
        hashes = len(line) - len(line.lstrip("#"))
        if 0 < hashes <= level and line[hashes : hashes + 1] == " ":
            break
        size += len(line.encode("utf-8"))
    return size


def main() -> int:
    os.chdir(Path(__file__).resolve().parents[1])

    fail = 0

    def say(text: str = "") -> None:
        print(text)

    def bad(text: str) -> None:
        nonlocal fail
        fail = 1
        print(f"  FAIL  {text}")

    md_files = list(iter_md_files(Path(".")))
    all_md_text = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in md_files)

    say("== broken relative links ==")
    n = 0
    for src, tgt in (pair for p in md_files for pair in relative_links(p)):
        if (src.parent / tgt).exists():
            n += 1
        else:
            bad(f"./{src} -> {tgt}")
    say(f"  {n} links resolve")

    say("== D-references with no decision file ==")
    for d in sorted(d_references(all_md_text)):
        num = int(d[1:])
        if not 1 <= num <= 99:
            continue
        if not glob(f"docs/plan/decisions/D{num:02d}-*.md"):
            bad(f"{d} referenced, but no docs/plan/decisions/D{num:02d}-*.md")

    say("== INT-references with no row in docs/plan/integrations.md ==")
    integrations = Path("docs/plan/integrations.md").read_text(encoding="utf-8")
    for i in sorted(int_references(all_md_text)):
        if f"**{i}**" not in integrations:
            bad(f"{i} referenced, no row in docs/plan/integrations.md")

    prose = [Path(f) for f in PROSE_FIXED]
    prose += sorted(Path("docs/plan").rglob("*.md"), key=str)

    say("== stale section/row references (use a stable ID instead) ==")
    # Backticked and double-quoted spans are stripped first: those are mentions of the
    # old notation (in history, in the glossary), not uses of it.
    hits = []
    for path in prose:
        for ln_no, line in enumerate(
            path.read_text(encoding="utf-8", errors="replace").splitlines(), 1
        ):
            if STALE_SECTION_RE.search(strip_mention_spans(line)):
                hits.append(f"{path}:{ln_no}: {line}")
    if hits:
        print("\n".join(hits))
        bad("replace the hits above with INT-nn")
    else:
        say("  none")

    say("== pointers into docs/GENERAL_PLAN.md for content that moved into docs/plan/ ==")
    # docs/GENERAL_PLAN.md is the core: principles, the account map, the two indexes. A
    # decision, a stage body or a numbered section is NOT in it, so a reference of that
    # shape is stale.
    rx = re.compile(GENERAL_PLAN_PTR_RE)
    hits = []
    for path in prose:
        for ln_no, line in enumerate(
            path.read_text(encoding="utf-8", errors="replace").splitlines(), 1
        ):
            if rx.search(line):
                hits.append(f"{path}:{ln_no}:{line}")
    if hits:
        print("\n".join(hits))
        bad("point at docs/plan/decisions/, docs/plan/stages/ or the docs/plan/ file that holds it")
    else:
        say("  none")

    say("== hard-coded account counts (they go stale when an account is added) ==")
    # A *quota* is a measured external fact and keeps its number; a count of *our* accounts
    # is derived from the account map and goes stale the day the map changes. Only the
    # second is flagged.
    hits = []
    for path in prose:
        for ln_no, line in enumerate(
            path.read_text(encoding="utf-8", errors="replace").splitlines(), 1
        ):
            if ACCOUNT_COUNT_RE.search(line) and not ACCOUNT_COUNT_EXCLUDE_RE.search(line):
                hits.append(f"{path}:{ln_no}:{line}")
    if hits:
        print("\n".join(hits))
        bad("write 'the accounts' / 'every governed account' instead")
    else:
        say("  none")

    say("== size budget (the whole point of the split) ==")
    for f, budget in SIZE_BUDGET.items():
        b = Path(f).stat().st_size
        say(f"  {f}: {b} bytes of {budget}")
        if b >= budget:
            bad(f"{f} over {budget // 1000} KB - move narrative to the file that owns it")
    for (f, heading), budget in SECTION_BUDGET.items():
        b = section_size(Path(f), heading)
        if b is None:
            bad(f'{f} has no section "{heading}"')
            continue
        say(f'  {f}, "{heading}": {b} bytes of {budget}')
        if b >= budget:
            bad(
                f'{f}, "{heading}" over {budget // 1000} KB - '
                "what a sitting ran belongs in the stage file's Status row and in its log"
            )

    say("OK" if fail == 0 else "FAILED")
    return fail


if __name__ == "__main__":
    sys.exit(main())
