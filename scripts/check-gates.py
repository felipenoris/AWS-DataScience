#!/usr/bin/env -S uv run --quiet
# check-gates.py - the commit gate and `make check` run the same scripts.
#
#   run:      ./scripts/check-gates.py
#   reads:    Makefile and .pre-commit-config.yaml. No AWS session, no side effect, nothing written.
#   exit:     0 clean | 1 at least one finding | 2 a file it cannot parse
#
# The list of offline checks is written twice: as the commands of the Makefile's `check` recipe and as
# the `entry:` lines of the local pre-commit hooks. The CI runs both (.github/workflows/offline-gates.yml),
# so a script added to one copy alone is a commit that passes on the laptop and fails in the pull
# request, or the reverse (Lesson 14). What is checked:
#
#   1. Every command of the `check` recipe is the entry of a local hook, and every local hook is a
#      command of the recipe, except the hooks NOT_IN_MAKE_CHECK names with their reason.
#   2. The Makefile's header comment names every script of the recipe by its file name, since it is
#      the list a reader takes for the gate.
#
# Blind spots, so nobody reads more into a green run (Lesson 13):
#
#   - A hook's `files:` filter is not read: a hook that never fires on the files its script reads
#     passes here, and only CI's `pre-commit run --all-files` runs it regardless.
#   - The upstream hooks (fmt, validate, tflint, the pre-commit-hooks fixers) are not compared: they
#     run no script of this repository.

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

import yaml

MAKEFILE = "Makefile"
PRE_COMMIT = ".pre-commit-config.yaml"

# Local hooks `make check` does not run, each with its reason.
NOT_IN_MAKE_CHECK = {
    "ruff-check": "formats and lints the staged Python; make check runs no linter",
    "ruff-format": "formats and lints the staged Python; make check runs no linter",
    "checkov": "a tool on PATH, not a script of this repository",
}

RECIPE_RE = re.compile(r"^check:\s*$")
COMMAND_RE = re.compile(r'"((?:\./|uv run )[^"]+)"')


def recipe_commands(lines: list[str]) -> list[str]:
    """The quoted commands of the `check` recipe, in their order."""
    commands = []
    inside = False
    for line in lines:
        if RECIPE_RE.match(line):
            inside = True
            continue
        if inside and not line.startswith("\t"):
            break
        if inside:
            commands += [" ".join(c.split()) for c in COMMAND_RE.findall(line)]
    return commands


def header(lines: list[str]) -> str:
    """The comment block that opens the Makefile."""
    out = []
    for line in lines:
        if not line.startswith("#"):
            break
        out.append(line.lstrip("#").strip())
    return " ".join(out)


def script_name(command: str) -> str:
    """The file name a reader knows a command by: `kb.py` for `./scripts/kb.py --check`."""
    for word in command.split():
        if word == "pytest":
            return word
        if word.startswith("./"):
            return word.rsplit("/", 1)[-1]
    return command.split()[0]


def main() -> int:
    os.chdir(Path(__file__).resolve().parents[1])

    fail = 0

    def bad(text: str) -> None:
        nonlocal fail
        fail = 1
        print(f"  FAIL  {text}")

    lines = Path(MAKEFILE).read_text(encoding="utf-8").splitlines()
    commands = recipe_commands(lines)
    try:
        config = yaml.safe_load(Path(PRE_COMMIT).read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        print(f"UNREAD - {PRE_COMMIT}: {e}")
        return 2
    if not commands:
        print(f"UNREAD - {MAKEFILE} has no `check:` recipe with quoted commands")
        return 2

    hooks = {}
    for repo in config.get("repos", []):
        if repo.get("repo") != "local":
            continue
        for hook in repo.get("hooks", []):
            hooks[hook["id"]] = " ".join(str(hook.get("entry", "")).split())

    print(f"== the `check` recipe and the local hooks of {PRE_COMMIT} run the same scripts ==")
    entries = {entry: hook_id for hook_id, entry in hooks.items()}
    for command in commands:
        if command in entries:
            print(f"  ok    {command}  (hook {entries[command]})")
        else:
            bad(f"{command}: in `make check`, and no local hook runs it")
    for hook_id, entry in hooks.items():
        if hook_id in NOT_IN_MAKE_CHECK:
            print(f"  --    {entry}  (hook {hook_id}: {NOT_IN_MAKE_CHECK[hook_id]})")
            continue
        if entry not in commands:
            bad(f"hook {hook_id} runs {entry}, which `make check` does not")
    for hook_id in NOT_IN_MAKE_CHECK:
        if hook_id not in hooks:
            bad(f"NOT_IN_MAKE_CHECK names hook {hook_id}, which {PRE_COMMIT} no longer has")

    print(f"== the header of {MAKEFILE} names every script of the recipe ==")
    text = header(lines)
    named = 0
    for command in commands:
        name = script_name(command)
        if re.search(rf"(?<![\w.-]){re.escape(name)}(?![\w-])", text) or re.search(
            rf"(?<![\w.-]){re.escape(name.removesuffix('.py'))}(?![\w.-])", text
        ):
            named += 1
        else:
            bad(f"{command}: the header's list of the `check` scripts does not name {name}")
    print(f"  {named} of {len(commands)} scripts named")

    print("OK" if fail == 0 else "FAILED")
    return fail


if __name__ == "__main__":
    sys.exit(main())
