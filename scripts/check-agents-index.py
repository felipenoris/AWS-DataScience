#!/usr/bin/env -S uv run --quiet
# check-agents-index.py - AGENTS.md still indexes the knowledge base it routes into.
#
#   run:      ./scripts/check-agents-index.py
#   reads:    AGENTS.md, the headings of the Markdown files it links and the names of the tracked
#             files. No AWS session, no side effect, nothing written.
#   exit:     0 clean | 1 at least one finding
#
# AGENTS.md is the first file an agent outside the project reads when it uses the repository as a
# knowledge base on AWS: the rules for answering from it and an index by service. What is mechanical
# about it is checked here:
#
#   1. A relative link names a tracked file or a folder that holds one, and a link with a fragment
#      names a heading of the Markdown file it points at, by GitHub's anchor. A command the file
#      quotes as `./path` names a tracked file.
#   2. The index reaches the whole knowledge base: every section and subsection of the supplement
#      is linked by its anchor, and every tracked Markdown file is linked unless a linked index
#      owns its folder (the stage files, the decisions, the logs), a linked README owns its unit
#      (an example, a copy of a GitLab project) or the page only redirects.
#   3. The file stays an index: it is loaded whole by the agents it serves, so it has a size budget.
#
# Blind spots, so nobody reads more into a green run (Lesson 13):
#
#   - Whether a row sends a reader to the right file is a reading: a link that resolves can still
#     be the wrong one for its service.
#   - The options a quoted command carries are not run here.
#   - A service the estate exercises with no file and no supplement section of its own fails
#     nothing.

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

from repohygiene.identifiers import tracked_files

INDEX = "AGENTS.md"
SUPPLEMENT = "docs/AWS_SUPPLEMENT.md"

# Bytes. The file is an agent's first read and costs context on every session that loads it.
SIZE_BUDGET = 40000

# The supplement's front matter: every other heading of level 2 or 3 is a section of entries.
FRONT_MATTER = ("Rules for an entry", "Searching this file", "Sections")

# Folders whose files are reached through an index of their own, which AGENTS.md must link.
INDEXED_FOLDERS = {
    "docs/plan/stages/": "docs/plan/stages/INDEX.md",
    "docs/plan/decisions/": "docs/plan/decisions/INDEX.md",
    "docs/log/": "docs/log/INDEX.md",
}

# Pages kept so that links in the stage logs still resolve; each only points at its successor.
REDIRECTS = ("docs/plan/runbooks/buildbox.md", "docs/plan/runbooks/redshift-connection.md")

LINK_RE = re.compile(r"\]\(([^)\s]+)\)")
HEADING_RE = re.compile(r"^(#{1,6}) +(.*?)\s*#*\s*$")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
COMMAND_RE = re.compile(r"(?<![\w/.])\./([\w./-]+)")
INLINE_LINK_RE = re.compile(r"\[([^\]]*)\]\([^)]*\)")
EXTERNAL = ("http://", "https://", "mailto:")


def headings(text: str) -> list[tuple[int, str]]:
    """``(level, text)`` for every heading outside a fenced block."""
    out = []
    fenced = False
    for line in text.splitlines():
        if FENCE_RE.match(line):
            fenced = not fenced
            continue
        if fenced:
            continue
        m = HEADING_RE.match(line)
        if m:
            out.append((len(m.group(1)), m.group(2)))
    return out


def anchor(heading: str) -> str:
    """GitHub's anchor for a heading: its text in lower case, punctuation dropped, spaces to hyphens."""
    text = INLINE_LINK_RE.sub(r"\1", heading).lower()
    return re.sub(r"[^\w\- ]", "", text).replace(" ", "-")


def anchors(text: str) -> set[str]:
    """Every anchor the file's headings produce, a repeated heading numbered as GitHub numbers it."""
    seen: dict[str, int] = {}
    out = set()
    for _, heading in headings(text):
        base = anchor(heading)
        n = seen.get(base, 0)
        seen[base] = n + 1
        out.add(base if n == 0 else f"{base}-{n}")
    return out


def unit_readme(rel: str, linked: set[str]) -> str | None:
    """The linked README that owns ``rel``: an example's, or a copied GitLab project's."""
    parts = rel.split("/")
    if parts[0] == "examples" and len(parts) > 3:
        owner = "/".join(parts[:2]) + "/README.md"
    elif parts[0] == "gitlab" and len(parts) > 4:
        owner = "/".join(parts[:3]) + "/README.md"
    else:
        return None
    return owner if owner in linked else None


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    os.chdir(root)

    fail = 0

    def bad(text: str) -> None:
        nonlocal fail
        fail = 1
        print(f"  FAIL  {text}")

    tracked = {p.relative_to(root).as_posix() for p in tracked_files(root)}
    folders = set()
    for name in tracked:
        parts = name.split("/")[:-1]
        folders.update("/".join(parts[:i]) + "/" for i in range(1, len(parts) + 1))

    index_path = Path(INDEX)
    if not index_path.is_file():
        print(f"  FAIL  {INDEX} does not exist")
        print("FAILED")
        return 1
    text = index_path.read_text(encoding="utf-8")

    print(f"== {INDEX}: links, anchors and quoted commands ==")
    linked: set[str] = set()
    fragments: dict[str, set[str]] = {}
    own = anchors(text)
    cache: dict[str, set[str]] = {}
    count = 0
    for n, line in enumerate(text.splitlines(), 1):
        for m in LINK_RE.finditer(line):
            target = m.group(1)
            if target.startswith(EXTERNAL):
                continue
            count += 1
            path, _, fragment = target.partition("#")
            if not path:
                if fragment not in own:
                    bad(f"{INDEX}:{n}: #{fragment} is no heading of this file")
                continue
            if path not in tracked and path not in folders:
                bad(f"{INDEX}:{n}: {path} is not a tracked file or a folder holding one")
                continue
            linked.add(path)
            if not fragment:
                continue
            if not path.endswith(".md"):
                bad(f"{INDEX}:{n}: {target} carries a fragment and is not a Markdown file")
                continue
            if path not in cache:
                cache[path] = anchors(Path(path).read_text(encoding="utf-8"))
            if fragment not in cache[path]:
                bad(f"{INDEX}:{n}: {path} has no heading whose anchor is #{fragment}")
            fragments.setdefault(path, set()).add(fragment)
    commands = 0
    for n, line in enumerate(text.splitlines(), 1):
        for m in COMMAND_RE.finditer(line):
            commands += 1
            if m.group(1) not in tracked:
                bad(f"{INDEX}:{n}: ./{m.group(1)} is not a tracked file")
    print(f"  {count} links and {commands} quoted commands read")

    print(f"== every section of {SUPPLEMENT} is linked by its anchor ==")
    sections = [
        heading
        for level, heading in headings(Path(SUPPLEMENT).read_text(encoding="utf-8"))
        if level in (2, 3) and heading not in FRONT_MATTER
    ]
    cited = fragments.get(SUPPLEMENT, set())
    for heading in sections:
        if anchor(heading) not in cited:
            bad(f'{INDEX} does not link "{heading}": {SUPPLEMENT}#{anchor(heading)}')
    print(f"  {len(sections)} sections and subsections")

    print("== every tracked Markdown file is linked, or owned by a linked index or README ==")
    for index in INDEXED_FOLDERS.values():
        if index not in linked:
            bad(f"{INDEX} does not link {index}, the index of its folder")
    reached = 0
    for rel in sorted(name for name in tracked if name.endswith(".md")):
        if rel == INDEX or rel in linked or rel in REDIRECTS:
            reached += 1
            continue
        if any(rel.startswith(folder) for folder in INDEXED_FOLDERS):
            reached += 1
            continue
        if unit_readme(rel, linked):
            reached += 1
            continue
        bad(
            f"{rel} is not linked from {INDEX}: add it to its service's row, or to the project's files"
        )
    print(f"  {reached} Markdown files reached")

    print("== size budget ==")
    size = index_path.stat().st_size
    print(f"  {INDEX}: {size} bytes of {SIZE_BUDGET}")
    if size >= SIZE_BUDGET:
        bad(f"{INDEX} over {SIZE_BUDGET // 1000} KB - a fact goes to the file that owns its kind")

    print("OK" if fail == 0 else "FAILED")
    return fail


if __name__ == "__main__":
    sys.exit(main())
