"""The scripts' parts that run without AWS: the demo's statements, the prompt's reading, the listing."""

from __future__ import annotations

import ast
import builtins
import datetime as dt

import demo
import pytest
import sessions
import shell
from conftest import FakeGlue


def test_every_statement_the_demo_sends_is_python():
    statements = [
        demo.VERSIONS,
        demo.STATE,
        demo.PLAN,
        demo.ACTION,
        demo.SHUFFLE,
        demo.SQL,
        demo.ERROR,
        demo.STILL_HERE,
        demo.write_and_read(
            "s3://example-projects-bucket/d/p/shared/space-glue-interactive/trades/"
        ),
        demo.read_table("curated.trades"),
        demo.rows_code("by_desk", 1000),
    ]
    for code in statements:
        ast.parse(code)
        assert len(code.encode()) <= 68000


@pytest.mark.parametrize(
    ("source", "complete"),
    [
        ("print(1)", True),
        ("df = (spark.range(10)", False),
        ("for i in range(3):", False),
        ("for i in range(3):\n    print(i)", False),
        ("for i in range(3):\n    print(i)\n", True),
    ],
)
def test_the_prompt_completes_statements_as_python_does(source, complete):
    assert shell.is_complete(source) is complete


def test_the_prompt_sends_a_block_at_its_empty_line(monkeypatch):
    typed = iter(["", "for i in range(3):", "    print(i)", ""])
    monkeypatch.setattr(builtins, "input", lambda prompt: next(typed))
    assert shell.read_statement() == "for i in range(3):\n    print(i)\n"


def test_the_prompt_discards_a_syntax_error(monkeypatch, capsys):
    typed = iter(["print(1))", ":quit"])
    monkeypatch.setattr(builtins, "input", lambda prompt: next(typed))
    assert shell.read_statement() == ":quit"
    assert "not sent" in capsys.readouterr().out


def test_the_listing_keeps_the_projects_sessions_across_pages():
    first = dt.datetime(2026, 12, 1, tzinfo=dt.timezone.utc)
    later = dt.datetime(2026, 12, 2, tzinfo=dt.timezone.utc)
    glue = FakeGlue(
        list_sessions=[
            {"Sessions": [{"Id": "p1234567-a", "CreatedOn": first}], "NextToken": "t"},
            {"Sessions": [{"Id": "other-b"}, {"Id": "p1234567-c", "CreatedOn": later}]},
        ]
    )
    found = sessions.project_sessions(glue, "p1234567")
    assert [s["Id"] for s in found] == ["p1234567-c", "p1234567-a"]
    assert glue.calls[1] == ("list_sessions", {"NextToken": "t"})
