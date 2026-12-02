"""demo.py's commands against client doubles: what each puts, reads, checks and deletes."""

from __future__ import annotations

import csv
import io
from decimal import Decimal
from pathlib import Path

import demo
import pytest
from fakes import (
    INBOX,
    PREFIX,
    SHARED,
    SPARK_OUTPUT,
    TARGET,
    FakeClient,
    bucket_with,
    client_error,
    wire,
)


def test_upload_puts_the_script_and_the_sample_where_the_task_reads_them(
    monkeypatch: pytest.MonkeyPatch, values_file: Path
) -> None:
    s3 = FakeClient("s3")
    wire(monkeypatch, s3=s3)
    assert demo.main(["upload", "--values", str(values_file)]) == 0
    puts = s3.kwargs("put_object")
    assert [(put["Bucket"], put["Key"]) for put in puts] == [
        ("awsds-sandbox-smus-projects", PREFIX + "glue/notional_by_desk.py"),
        ("awsds-sandbox-smus-projects", INBOX + "trades.csv"),
    ]
    assert puts[0]["Body"] == demo.SCRIPT.read_bytes()
    assert puts[1]["Body"] == demo.SAMPLE.read_bytes()


def test_upload_rows_puts_synthetic_trades(
    monkeypatch: pytest.MonkeyPatch, values_file: Path
) -> None:
    s3 = FakeClient("s3")
    wire(monkeypatch, s3=s3)
    assert demo.main(["upload", "--values", str(values_file), "--rows", "100"]) == 0
    lines = s3.kwargs("put_object")[1]["Body"].decode("utf-8").splitlines()
    assert len(lines) == 101
    assert lines[0] == demo.SAMPLE.read_text(encoding="utf-8").splitlines()[0]


def test_synthetic_trades_are_repeatable_and_fit_the_schema() -> None:
    data = demo.synthetic_trades(500)
    assert data == demo.synthetic_trades(500)
    for row in csv.DictReader(io.StringIO(data.decode("utf-8"))):
        assert row["desk"] in demo.INSTRUMENTS
        assert row["instrument"] in {name for name, _ in demo.INSTRUMENTS[row["desk"]]}
        assert 1 <= int(row["quantity"]) <= 500
        assert -Decimal(row["price"]).as_tuple().exponent <= 4
        assert row["trade_date"].startswith("2026-10-")


def test_the_samples_sums() -> None:
    assert demo.expected_totals([demo.SAMPLE.read_text(encoding="utf-8")]) == {
        "credit": (3, 120, Decimal("11953.50")),
        "fx": (3, 1050, Decimal("2222.00")),
        "rates": (4, 360, Decimal("35675.00")),
    }


def test_the_sums_round_half_up_as_spark_does() -> None:
    text = "trade_date,desk,instrument,quantity,price\n2026-10-01,fx,EURUSD,1,1.0050\n"
    assert demo.expected_totals([text])["fx"][2] == Decimal("1.01")


def test_result_reads_the_part_files_and_checks_them(
    monkeypatch: pytest.MonkeyPatch, values_file: Path, capsys: pytest.CaptureFixture
) -> None:
    s3 = bucket_with(
        {
            TARGET + "_SUCCESS": "",
            TARGET + "part-00000-0f-c000.csv": SPARK_OUTPUT,
            INBOX + "trades.csv": demo.SAMPLE.read_text(encoding="utf-8"),
        }
    )
    wire(monkeypatch, s3=s3)
    assert demo.main(["result", "--values", str(values_file)]) == 0
    out = capsys.readouterr().out
    assert "equal the sums of 1 inbox file(s)" in out
    assert [kwargs["Key"] for kwargs in s3.kwargs("get_object")] == [
        TARGET + "part-00000-0f-c000.csv",
        INBOX + "trades.csv",
    ]


def test_result_names_the_desk_that_differs(
    monkeypatch: pytest.MonkeyPatch, values_file: Path, capsys: pytest.CaptureFixture
) -> None:
    s3 = bucket_with(
        {
            TARGET + "part-00000-0f-c000.csv": SPARK_OUTPUT.replace("2222.00", "2222.01"),
            INBOX + "trades.csv": demo.SAMPLE.read_text(encoding="utf-8"),
        }
    )
    wire(monkeypatch, s3=s3)
    assert demo.main(["result", "--values", str(values_file)]) == 1
    assert "  fx: the job wrote" in capsys.readouterr().out


def test_result_before_any_run(monkeypatch: pytest.MonkeyPatch, values_file: Path) -> None:
    wire(monkeypatch, s3=bucket_with({}))
    assert demo.main(["result", "--values", str(values_file)]) == 1


def test_run_creates_starts_waits_and_prints_the_drivers_log(
    monkeypatch: pytest.MonkeyPatch, values_file: Path, capsys: pytest.CaptureFixture
) -> None:
    glue = FakeClient(
        "glue",
        get_job=client_error("EntityNotFoundException", "GetJob"),
        start_job_run={"JobRunId": "jr_1"},
        get_job_run={"JobRun": {"Id": "jr_1", "JobRunState": "FAILED", "ErrorMessage": "boom"}},
    )
    logs = FakeClient(
        "logs",
        describe_log_streams={"logStreams": [{"logStreamName": "jr_1-driver"}]},
        get_log_events=[
            {
                "events": [{"message": "Traceback (most recent call last):"}],
                "nextForwardToken": "f/1",
            },
            {"events": [], "nextForwardToken": "f/1"},
        ],
    )
    wire(monkeypatch, glue=glue, logs=logs)
    assert demo.main(["run", "--values", str(values_file)]) == 1
    assert glue.methods() == ["get_job", "create_job", "start_job_run", "get_job_run"]
    assert logs.kwargs("describe_log_streams")[0]["logGroupName"] == "datazone-p1-dev/output"
    out = capsys.readouterr().out
    assert "ErrorMessage: boom" in out
    assert "Traceback (most recent call last):" in out


def test_run_no_wait_returns_after_the_start(
    monkeypatch: pytest.MonkeyPatch, values_file: Path
) -> None:
    glue = FakeClient(
        "glue",
        get_job=client_error("EntityNotFoundException", "GetJob"),
        start_job_run={"JobRunId": "jr_1"},
    )
    wire(monkeypatch, glue=glue)
    assert demo.main(["run", "--no-wait", "--values", str(values_file)]) == 0
    assert glue.methods()[-1] == "start_job_run"


def test_wait_takes_the_newest_run_and_reads_the_error_group(
    monkeypatch: pytest.MonkeyPatch, values_file: Path
) -> None:
    glue = FakeClient(
        "glue",
        get_job_runs={"JobRuns": [{"Id": "jr_2"}]},
        get_job_run={"JobRun": {"Id": "jr_2", "JobRunState": "SUCCEEDED"}},
    )
    logs = FakeClient("logs", describe_log_streams={"logStreams": []})
    wire(monkeypatch, glue=glue, logs=logs)
    assert demo.main(["wait", "--log", "error", "--values", str(values_file)]) == 0
    assert glue.kwargs("get_job_run")[0]["RunId"] == "jr_2"
    assert logs.kwargs("describe_log_streams")[0]["logGroupName"] == "datazone-p1-dev/error"
    assert logs.kwargs("get_log_events") == []


def test_clean_without_yes_deletes_nothing(
    monkeypatch: pytest.MonkeyPatch, values_file: Path
) -> None:
    s3 = bucket_with({INBOX + "trades.csv": "x"})
    glue = FakeClient("glue")
    wire(monkeypatch, s3=s3, glue=glue)
    assert demo.main(["clean", "--values", str(values_file)]) == 1
    assert glue.calls == [] and s3.kwargs("delete_objects") == []


def test_clean_deletes_the_job_and_the_examples_objects(
    monkeypatch: pytest.MonkeyPatch, values_file: Path
) -> None:
    s3 = bucket_with({INBOX + "trades.csv": "x", TARGET + "part-00000.csv": "y"})
    glue = FakeClient("glue")
    wire(monkeypatch, s3=s3, glue=glue)
    assert demo.main(["clean", "--yes", "--values", str(values_file)]) == 0
    assert glue.kwargs("delete_job") == [{"JobName": "space-glue-job-p1"}]
    assert s3.kwargs("list_objects_v2")[0]["Prefix"] == PREFIX
    deleted = s3.kwargs("delete_objects")[0]["Delete"]["Objects"]
    assert sorted(item["Key"] for item in deleted) == [
        INBOX + "trades.csv",
        TARGET + "part-00000.csv",
    ]


def test_a_refusal_exits_2_and_prints_it_whole(
    monkeypatch: pytest.MonkeyPatch, values_file: Path, capsys: pytest.CaptureFixture
) -> None:
    glue = FakeClient(
        "glue", get_job=client_error("AccessDeniedException", "GetJob", "no identity-based policy")
    )
    wire(monkeypatch, glue=glue)
    assert demo.main(["run", "--values", str(values_file)]) == 2
    assert "GetJob: AccessDeniedException: no identity-based policy" in capsys.readouterr().err


def test_render_makes_no_call(values_file: Path, capsys: pytest.CaptureFixture) -> None:
    assert demo.main(["render", "--values", str(values_file)]) == 0
    out = capsys.readouterr().out
    assert f'"ScriptLocation": "{SHARED}space-glue-job/glue/notional_by_desk.py"' in out
    assert "Task fields no request carries: retries" in out
