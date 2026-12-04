#!/usr/bin/env -S uv run --quiet
# kb.py - the knowledge base's stable identifiers resolved to their definitions, and its titles searched.
#
#   run:      ./scripts/kb.py SUP-129 TM-26 EXC-13 INV-09 INT-11 D26 L47 OQ24 S6d CT-21
#             ./scripts/kb.py 'Lesson 47' 'OQ 24' 'Stage 6d'      the spellings the prose uses
#             ./scripts/kb.py --find 'access grant'               entries whose title matches
#             ./scripts/kb.py --find 'PendingCheckout' --body     entries whose text matches
#             ./scripts/kb.py --cites TM-26                       every tracked line citing an id
#             ./scripts/kb.py --list TM                           a family's ids and titles
#             ./scripts/kb.py --list SUP --section 'lake formation'   one section's entries
#             ./scripts/kb.py --find 'kms' --body --section glue  a search inside one section
#             ./scripts/kb.py --check                             duplicates and dangling citations
#   reads:    the defining files below and, for --cites, --check and a check id, the tracked tree.
#             No AWS session, no side effect, nothing written.
#   exit:     0 every id found, or --check clean | 1 an id with no definition, a search or a section
#             that matches nothing, or a --check finding | 2 an argument that names no family
#
# An identifier is defined once, in the file that owns its family, and cited by id everywhere else.
# The families and where each is defined:
#
#   SUP-nnn   docs/AWS_SUPPLEMENT.md          a list item opening with `SUP-nnn` and a bold title
#   INV-nn    docs/AWS_STATE.md               a table row opening with **INV-nn**
#   EXC-nn    docs/AWS_STATE.md               a table row opening with **EXC-nn**, struck when closed
#   TM-nn     docs/plan/threat-model.md       a table row opening with **TM-nn**
#   INT-nn    docs/plan/integrations.md       a table row opening with **INT-nn**
#   Dn        docs/plan/decisions/INDEX.md    the decision's row, which links its file
#   Ln        docs/plan/lessons.md            `N. **title**` up to Lesson 60, `## Lesson N — title` after
#   OQn       docs/plan/open-questions.md     `N. **question**`
#   Sxx       docs/plan/stages/stage-NN*.md   the stage file's header rows, and its log's path
#
# Any other `AB-n` is a check id of an instrument (`CT-21` is ./aws/catalog.py's, `WH-14`
# ./aws/warehouse.py's): it resolves to the lines of aws/, scripts/ and ci-gates/ that name it, a
# comment header first.
#
# --check covers what no other gate does: duplicate ids in every family, and citations of a TM, EXC,
# INV, Lesson or OQ number that no definition carries. SUP-nnn citations are
# ./scripts/check-aws-supplement.py's, D and INT ./scripts/check-plan-refs.py's.

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

SUPPLEMENT = "docs/AWS_SUPPLEMENT.md"
STATE = "docs/AWS_STATE.md"
THREATS = "docs/plan/threat-model.md"
INTEGRATIONS = "docs/plan/integrations.md"
DECISIONS = "docs/plan/decisions/INDEX.md"
LESSONS = "docs/plan/lessons.md"
QUESTIONS = "docs/plan/open-questions.md"
STAGES = "docs/plan/stages"
LOGS = "docs/log"

# The order --find and --list print families in.
FAMILIES = ("SUP", "INV", "EXC", "TM", "INT", "D", "L", "OQ")

# Folders whose code defines the instruments' check ids.
CHECK_ROOTS = ("aws/", "scripts/", "ci-gates/")

# What a tracked file may cite an id in. Anything else is binary or not ours.
TEXT_SUFFIXES = {".md", ".tf", ".tftpl", ".py", ".sh", ".yml", ".yaml", ".hcl", ".json", ""}

TITLE_WIDTH = 160

# One argument may carry several ids, and an id may be spelled as the prose spells it.
TOKEN_RE = re.compile(
    r"(?P<sup>SUP-\d{1,3})"
    r"|(?P<row>(?:INV|EXC|TM|INT)-\d{1,2})\b"
    r"|(?P<lesson>(?:Lesson|L)\s*-?\s*\d{1,3})\b"
    r"|(?P<oq>OQ\s*-?\s*\d{1,2})\b"
    r"|(?P<stage>(?:Stage|S)\s*-?\s*\d{1,2}[a-z]?)\b"
    r"|(?P<decision>D\d{1,2})\b"
    r"|(?P<check>[A-Z]{2,4}-\d{1,3})\b",
    re.IGNORECASE,
)

ROW_RE = re.compile(r"^\| (~~)?\*\*(INV|EXC|TM|INT)-(\d+)\*\*(~~)? \|(.*)$")
SUP_RE = re.compile(r"^- `SUP-(\d{3})` ")
DECISION_RE = re.compile(r"^\| \[D(\d+)\]\(([^)]+)\) \| (.+)$")
NUMBERED_RE = re.compile(r"^(\d+)\. \*\*")
LESSON_HEADING_RE = re.compile(r"^## Lesson (\d+) [—-] (.*)$")
BOLD_RE = re.compile(r"\*\*(.+?)\*\*", re.S)
HEADER_ROW_RE = re.compile(r"^\| \*\*(Status|Prerequisites|Consumes|Proves)\*\* \|")

# Citations --check resolves. A list after "Lessons" or "OQ" ("Lessons 33 and 51", "OQ 12-15, 20 and
# 21") is read as a run of numbers; a range's ends are checked, not its interior. A number is never
# the head of a longer one ("Lesson 38, 2026-11-01" cites 38 alone). Number 00 is a placeholder: the
# self-checks of aws/catalog.py write `EXC-00` as a sample exception.
CITE_ROW_RE = re.compile(r"\b(TM|EXC|INV)-(\d{1,3})\b")
CITE_RUN = r"(\d{1,3}(?!\d)(?:(?:, | and | to |-|–)\d{1,3}(?!\d))*)"
CITE_LESSON_RE = re.compile(r"\bLessons? " + CITE_RUN)
CITE_OQ_RE = re.compile(r"\b(?:OQs? ?|[Oo]pen questions? )" + CITE_RUN)


@dataclass
class Entry:
    family: str
    num: int
    path: str
    line: int
    title: str
    text: str
    where: str = ""
    section: str = ""

    @property
    def place(self) -> str:
        """The headings above the entry: its section, and its subsection where it has one."""
        return f"{self.section}: {self.where}" if self.section else self.where

    @property
    def ident(self) -> str:
        if self.family == "SUP":
            return f"SUP-{self.num:03d}"
        if self.family in ("INV", "EXC", "TM", "INT"):
            return f"{self.family}-{self.num:02d}"
        return f"{self.family}{self.num}"


def plain(text: str) -> str:
    """One line of ``text`` with the Markdown emphasis and the line breaks taken out."""
    text = re.sub(r"\s+", " ", text)
    return text.replace("**", "").replace("~~", "").strip()


def clip(text: str, width: int = TITLE_WIDTH) -> str:
    return text if len(text) <= width else text[: width - 1].rstrip() + "…"


def bold_title(text: str) -> str:
    m = BOLD_RE.search(text)
    return plain(m.group(1)) if m else plain(text)


def read_lines(path: str) -> list[str]:
    return Path(path).read_text(encoding="utf-8").splitlines()


def blocks(lines: list[str], start_re, stop) -> list[tuple[int, re.Match, list[str], str]]:
    """``(line, match, block, heading)`` for every block opening at ``start_re``.

    A block runs until the next opening, a line ``stop`` accepts, or the end of the file, with its
    trailing blank lines dropped. ``heading`` is the last ``#`` heading above the opening.
    """
    out = []
    heading = ""
    current = None
    for n, line in enumerate(lines, 1):
        m = start_re.match(line)
        if m or stop(line):
            if current:
                out.append(current)
                current = None
        if line.startswith("#"):
            heading = line.lstrip("#").strip()
        if m:
            current = (n, m, [line], heading)
        elif current:
            current[2].append(line)
    if current:
        out.append(current)
    trimmed = []
    for n, m, block, where in out:
        while block and not block[-1].strip():
            block.pop()
        trimmed.append((n, m, block, where))
    return trimmed


def parse_supplement() -> list[Entry]:
    def stop(line: str) -> bool:
        return line.startswith("#") or line.startswith("- ")

    lines = read_lines(SUPPLEMENT)
    # A service's section is a `## ` heading, and the larger ones divide into `### ` subsections.
    section_at = []
    section = ""
    for line in lines:
        if line.startswith("## "):
            section = line[3:].strip()
        section_at.append(section)

    entries = []
    for n, m, block, where in blocks(lines, SUP_RE, stop):
        text = "\n".join(block)
        above = section_at[n - 1]
        entries.append(
            Entry(
                "SUP",
                int(m.group(1)),
                SUPPLEMENT,
                n,
                bold_title(text),
                text,
                where,
                above if above != where else "",
            )
        )
    return entries


def parse_rows(path: str, family: str) -> list[Entry]:
    entries = []
    heading = ""
    for n, line in enumerate(read_lines(path), 1):
        if line.startswith("#"):
            heading = line.lstrip("#").strip()
            continue
        m = ROW_RE.match(line)
        if not m or m.group(2) != family:
            continue
        cell = m.group(5).split(" | ")[0]
        title = ("[closed] " if m.group(1) else "") + plain(cell)
        entries.append(Entry(family, int(m.group(3)), path, n, title, line, heading))
    return entries


def parse_decisions() -> list[Entry]:
    entries = []
    for n, line in enumerate(read_lines(DECISIONS), 1):
        m = DECISION_RE.match(line)
        if not m:
            continue
        cells = [c.strip() for c in m.group(3).split(" | ")]
        title = plain(f"{cells[0]}: {cells[1]}") if len(cells) > 1 else plain(cells[0])
        text = f"{line}\nfile: docs/plan/decisions/{m.group(2)}"
        entries.append(Entry("D", int(m.group(1)), DECISIONS, n, title, text))
    return entries


def parse_numbered(path: str, family: str) -> list[Entry]:
    """``N. **title**`` items, and for the lessons the ``## Lesson N — title`` headings after them."""
    lines = read_lines(path)

    def stop(line: str) -> bool:
        return line.startswith("#") or bool(NUMBERED_RE.match(line))

    entries = []
    for n, m, block, where in blocks(lines, NUMBERED_RE, stop):
        text = "\n".join(block)
        entries.append(Entry(family, int(m.group(1)), path, n, bold_title(text), text, where))
    if family == "L":

        def stop_heading(line: str) -> bool:
            return line.startswith("## ") or line.startswith("# ")

        for n, m, block, _ in blocks(lines, LESSON_HEADING_RE, stop_heading):
            text = "\n".join(block)
            entries.append(Entry("L", int(m.group(1)), path, n, plain(m.group(2)), text))
    return entries


def load(family: str) -> list[Entry]:
    if family == "SUP":
        return parse_supplement()
    if family in ("INV", "EXC"):
        return parse_rows(STATE, family)
    if family == "TM":
        return parse_rows(THREATS, family)
    if family == "INT":
        return parse_rows(INTEGRATIONS, family)
    if family == "D":
        return parse_decisions()
    if family == "L":
        return parse_numbered(LESSONS, "L")
    if family == "OQ":
        return parse_numbered(QUESTIONS, "OQ")
    raise ValueError(family)


_CACHE: dict[str, list[Entry]] = {}


def entries_of(family: str) -> list[Entry]:
    if family not in _CACHE:
        _CACHE[family] = load(family)
    return _CACHE[family]


def tracked_files() -> list[str]:
    out = subprocess.run(["git", "ls-files", "-z"], capture_output=True, text=True, check=True)
    return sorted(name for name in out.stdout.split("\0") if name)


def tracked_text(paths: list[str]):
    for rel in paths:
        if Path(rel).suffix not in TEXT_SUFFIXES and Path(rel).name != "Makefile":
            continue
        try:
            text = Path(rel).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        yield rel, text


def normalize(token: re.Match) -> tuple[str, str]:
    """``(family, key)`` for a token: the family's name and the id as this script spells it."""
    kind = token.lastgroup
    raw = token.group(0)
    num = re.search(r"\d+[a-z]?$", raw, re.I).group(0)
    if kind == "sup":
        return "SUP", f"SUP-{int(num):03d}"
    if kind == "row":
        family = raw.split("-")[0].upper()
        return family, f"{family}-{int(num):02d}"
    if kind == "lesson":
        return "L", f"L{int(num)}"
    if kind == "oq":
        return "OQ", f"OQ{int(num)}"
    if kind == "stage":
        return "S", f"S{num.lower()}"
    if kind == "decision":
        return "D", f"D{int(num)}"
    return "CHECK", raw.upper()


def resolve_stage(key: str) -> bool:
    m = re.match(r"S(\d+)([a-z]?)$", key)
    slug = f"{int(m.group(1)):02d}{m.group(2)}"
    files = sorted(Path(STAGES).glob(f"stage-{slug}-*.md"))
    if not files:
        print(f"{key}: no {STAGES}/stage-{slug}-*.md")
        return False
    stage = files[0]
    print(f"== Stage {slug.lstrip('0') or '0'}: {stage}")
    for n, line in enumerate(stage.read_text(encoding="utf-8").splitlines(), 1):
        if HEADER_ROW_RE.match(line):
            print(f"  {n}: {clip(plain(line.strip('| ')), 400)}")
    logs = sorted(Path(LOGS).glob(f"log-stage-{slug}-*.md"))
    if logs:
        size = logs[0].stat().st_size // 1000
        print(f"  log: {logs[0]} ({size} KB); outline: grep -n -E '^#{{2,3}} ' {logs[0]}")
    else:
        print("  log: none")
    return True


def check_lines(key: str) -> list[tuple[int, str, int, str]]:
    """``(rank, path, line, text)`` for the lines of the instruments' code that name ``key``."""
    word = re.compile(rf"(?<![A-Za-z0-9_-]){re.escape(key)}(?![0-9])")
    header = re.compile(rf"^#\s+`?{re.escape(key)}\b")
    hits = []
    paths = [p for p in tracked_files() if p.startswith(CHECK_ROOTS)]
    for rel, text in tracked_text(paths):
        for n, line in enumerate(text.splitlines(), 1):
            if word.search(line):
                rank = 0 if header.match(line) else 1 if f'"{key}"' in line else 2
                hits.append((rank, rel, n, line.strip()))
    return sorted(hits)


def resolve(family: str, key: str, short: bool) -> bool:
    if family == "S":
        return resolve_stage(key)
    if family == "CHECK":
        hits = check_lines(key)
        if not hits:
            print(f"{key}: no definition in {', '.join(CHECK_ROOTS)} or aws/INDEX.md")
            return False
        print(f"== {key}: an instrument's check id ({len(hits)} lines)")
        for _, rel, n, line in hits[: 3 if short else 8]:
            print(f"  {rel}:{n}: {clip(line, 200)}")
        return True
    found = [e for e in entries_of(family) if e.ident == key]
    if not found:
        print(f"{key}: not defined where its family is ({family})")
        return False
    for e in found:
        where = f"  [{e.place}]" if e.place else ""
        print(f"== {e.ident}  {e.path}:{e.line}{where}")
        print(clip(e.title, 400) if short else e.text)
    return True


def find(pattern: str, body: bool, section: str | None) -> int:
    rx = re.compile(pattern, re.I)
    under = re.compile(section, re.I) if section else None
    count = 0
    for family in FAMILIES:
        for e in entries_of(family):
            if under and not under.search(e.place):
                continue
            haystack = plain(e.text) if body else e.title
            if rx.search(haystack):
                count += 1
                where = f" [{e.place}]" if e.place and family == "SUP" else ""
                print(f"{e.ident:8} {e.path}:{e.line}{where}  {clip(e.title)}")
    print(f"{count} entries")
    return 0 if count else 1


def list_family(family: str, section: str | None) -> int:
    family = family.upper().rstrip("-")
    if family not in FAMILIES:
        print(f"no family {family!r}; the families are {', '.join(FAMILIES)}", file=sys.stderr)
        return 2
    under = re.compile(section, re.I) if section else None
    top = sub = None
    count = 0
    for e in sorted(entries_of(family), key=lambda e: e.line):
        if under and not under.search(e.place):
            continue
        count += 1
        if family == "SUP":
            if (e.section or e.where) != top:
                top, sub = e.section or e.where, None
                print(f"## {top}")
            if e.section and e.where != sub:
                sub = e.where
                print(f"### {sub}")
        print(f"{e.ident:8} {e.line:5}  {clip(e.title)}")
    if under and not count:
        print(f"no {family} entry under a heading matching {section!r}", file=sys.stderr)
        return 1
    return 0


def citation_patterns(family: str, key: str) -> list[str]:
    num = re.search(r"\d+[a-z]?$", key).group(0)
    if family == "L":
        return [f"Lesson {num}"]
    if family == "OQ":
        return [f"OQ {num}", f"OQ{num}", f"open question {num}"]
    if family == "S":
        return [f"Stage {num}"]
    return [key]


def cites(family: str, key: str) -> int:
    args = ["git", "grep", "-n", "-I", "-i", "-w", "-F"]
    for p in citation_patterns(family, key):
        args += ["-e", p]
    out = subprocess.run(args, capture_output=True, text=True)
    lines = [ln for ln in out.stdout.splitlines() if ln]
    files = set()
    for ln in lines:
        path, n, text = ln.split(":", 2)
        files.add(path)
        low = text.lower()
        at = min(
            (low.find(p.lower()) for p in citation_patterns(family, key) if p.lower() in low),
            default=0,
        )
        lo = max(0, at - 70)
        snippet = ("…" if lo else "") + text[lo : at + 90].strip()
        print(f"{path}:{n}: {snippet}")
    print(f"{len(lines)} lines in {len(files)} files")
    return 0 if lines else 1


def numbers_in(run: str) -> list[int]:
    return [int(x) for x in re.findall(r"\d+", run)]


def check() -> int:
    fail = 0

    def bad(text: str) -> None:
        nonlocal fail
        fail = 1
        print(f"  FAIL  {text}")

    defined: dict[str, set[int]] = {}
    print("== every family parses, each id defined once ==")
    for family in FAMILIES:
        seen: dict[int, Entry] = {}
        for e in entries_of(family):
            if e.num in seen:
                bad(f"{e.ident} defined at {e.path}:{seen[e.num].line} and at line {e.line}")
            seen[e.num] = e
        defined[family] = set(seen)
        print(f"  {family:4} {len(seen):4} ids, the highest {max(seen) if seen else '-'}")
        if not seen:
            bad(f"no {family} entry parsed")

    print("== citations of TM, EXC, INV, Lesson and OQ numbers ==")
    cited = 0
    for rel, text in tracked_text(tracked_files()):
        for n, line in enumerate(text.splitlines(), 1):
            for m in CITE_ROW_RE.finditer(line):
                cited += 1
                if int(m.group(2)) not in defined[m.group(1)] | {0}:
                    bad(f"{rel}:{n}: {m.group(0)} has no row")
            for rx, family, label in ((CITE_LESSON_RE, "L", "Lesson"), (CITE_OQ_RE, "OQ", "OQ")):
                for m in rx.finditer(line):
                    for num in numbers_in(m.group(1)):
                        cited += 1
                        if num not in defined[family]:
                            bad(f"{rel}:{n}: {label} {num} has no entry ({clip(m.group(0), 60)})")
    print(f"  {cited} citations read")
    print("OK" if fail == 0 else "FAILED")
    return fail


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Resolve the knowledge base's stable ids, search its titles, list its citations.",
    )
    parser.add_argument("ids", nargs="*", help="SUP-129, TM-26, EXC-13, D26, L47, OQ24, S6d, CT-21")
    parser.add_argument("--find", metavar="REGEX", help="entries whose title matches, every family")
    parser.add_argument("--body", action="store_true", help="with --find, match the entry's text")
    parser.add_argument("--cites", metavar="ID", help="every tracked line that cites the id")
    parser.add_argument("--list", metavar="FAMILY", help=f"one of {', '.join(FAMILIES)}")
    parser.add_argument(
        "--section",
        metavar="REGEX",
        help="with --list or --find, only the entries under a heading that matches",
    )
    parser.add_argument("--short", action="store_true", help="print the title, not the entry")
    parser.add_argument("--check", action="store_true", help="duplicate ids, dangling citations")
    args = parser.parse_args()

    os.chdir(Path(__file__).resolve().parents[1])

    if args.check:
        return check()
    if args.find:
        return find(args.find, args.body, args.section)
    if args.list:
        return list_family(args.list, args.section)
    if args.cites:
        tokens = list(TOKEN_RE.finditer(args.cites))
        if not tokens:
            print(f"{args.cites!r} names no family", file=sys.stderr)
            return 2
        return cites(*normalize(tokens[0]))
    if not args.ids:
        parser.print_help()
        return 2

    joined = " ".join(args.ids)
    tokens = list(TOKEN_RE.finditer(joined))
    if not tokens:
        print(f"{joined!r} names no family", file=sys.stderr)
        return 2
    ok = True
    for token in tokens:
        ok = resolve(*normalize(token), args.short) and ok
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
