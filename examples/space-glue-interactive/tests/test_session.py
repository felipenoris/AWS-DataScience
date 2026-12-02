"""GlueSession's calls, in order, each one valid for botocore's Glue model."""

from __future__ import annotations

import pytest
import session as S
from botocore.validate import validate_parameters
from conftest import MODEL, FakeGlue, client_error


def session_answer(status: str, **fields) -> dict:
    return {"Session": {"Id": "x", "Status": status, **fields}}


def statement_answer(state: str, **output) -> dict:
    return {"Statement": {"Id": 0, "State": state, "Output": output}}


def printed(text: str) -> dict:
    return statement_answer("AVAILABLE", Status="AVAILABLE", Data={"TextPlain": text})


def test_create_request_is_valid_for_the_model(values):
    for name in S.PRESETS:
        request = S.create_request(values, name)
        validate_parameters(request, MODEL.operation_model("CreateSession").input_shape)


def test_create_request_names_the_project(values):
    request = S.create_request(values, "job")
    assert request["Id"].startswith("p1234567-")
    assert request["Role"] == "arn:aws:iam::000000000000:role/datazone_usr_role_p1234567_e7654321"
    assert request["Connections"]["Connections"] == [
        "datazone-glue-network-connection-subnet-0aaaaaaaaaaaaaaaa-p1234567-dev",
        "datazone-glue-network-connection-subnet-0bbbbbbbbbbbbbbbb-p1234567-dev",
    ]
    assert request["Tags"] == {"AmazonDataZoneProject": "p1234567"}
    assert request["Command"] == {"Name": "glueetl", "PythonVersion": "3"}


def test_every_preset_bounds_the_session(values):
    for name in S.PRESETS:
        request = S.create_request(values, name)
        assert 1 <= request["IdleTimeout"] <= request["Timeout"] <= 120


def test_an_override_replaces_a_field(values):
    assert S.create_request(values, "job", IdleTimeout=30)["IdleTimeout"] == 30


def test_an_unknown_preset_is_refused(values):
    with pytest.raises(ValueError, match="no preset"):
        S.create_request(values, "huge")


def test_spark_conf_chains_settings():
    assert S.spark_conf({"a": "1", "b": "2"}) == "a=1 --conf b=2"


def test_start_waits_for_ready_then_defines_spark(values):
    glue = FakeGlue(
        create_session=[session_answer("PROVISIONING")],
        get_session=[session_answer("PROVISIONING"), session_answer("READY")],
        run_statement=[{"Id": 0}],
        get_statement=[statement_answer("RUNNING"), printed("")],
    )
    request = S.create_request(values, "job")
    session = S.GlueSession.start(glue, request)
    assert session.id == request["Id"]
    assert glue.methods() == [
        "create_session",
        "get_session",
        "get_session",
        "run_statement",
        "get_statement",
        "get_statement",
    ]
    assert glue.calls[3][1]["Code"] == S.SPARK_BOOTSTRAP


def test_a_session_that_fails_to_start_is_stopped(values):
    glue = FakeGlue(
        create_session=[session_answer("PROVISIONING")],
        get_session=[session_answer("FAILED", ErrorMessage="the connection does not exist")],
        stop_session=[client_error("IllegalSessionStateException", "StopSession")],
    )
    with pytest.raises(RuntimeError, match="the connection does not exist"):
        S.GlueSession.start(glue, S.create_request(values, "job"))
    assert glue.methods()[-1] == "stop_session"


def test_run_returns_what_the_code_printed():
    glue = FakeGlue(
        run_statement=[{"Id": 4}],
        get_statement=[statement_answer("WAITING"), statement_answer("RUNNING"), printed("42\n")],
    )
    assert S.GlueSession(glue, "p1234567-a").run("print(6 * 7)") == "42\n"
    assert glue.calls[1][1] == {"SessionId": "p1234567-a", "Id": 4}


def test_a_statement_that_raises_carries_the_remote_error():
    glue = FakeGlue(
        run_statement=[{"Id": 1}],
        get_statement=[
            statement_answer(
                "AVAILABLE",
                Status="ERROR",
                ErrorName="AnalysisException",
                ErrorValue="[TABLE_OR_VIEW_NOT_FOUND] no_such_table",
                Traceback=["Traceback (most recent call last):\n", '  File "<stdin>", line 1\n'],
            )
        ],
    )
    with pytest.raises(S.StatementError) as caught:
        S.GlueSession(glue, "p1234567-a").run('spark.table("no_such_table")')
    assert caught.value.name == "AnalysisException"
    assert "TABLE_OR_VIEW_NOT_FOUND" in caught.value.value
    assert len(caught.value.traceback) == 2


def test_a_cancelled_statement_raises():
    glue = FakeGlue(run_statement=[{"Id": 2}], get_statement=[statement_answer("CANCELLED")])
    with pytest.raises(RuntimeError, match="CANCELLED"):
        S.GlueSession(glue, "p1234567-a").run("x = 1")


def test_ctrl_c_cancels_the_running_statement():
    glue = FakeGlue(
        run_statement=[{"Id": 3}],
        get_statement=[statement_answer("RUNNING"), KeyboardInterrupt()],
        cancel_statement=[{}],
    )
    with pytest.raises(KeyboardInterrupt):
        S.GlueSession(glue, "p1234567-a").run("spark.range(10**12).count()")
    assert glue.calls[-1] == ("cancel_statement", {"SessionId": "p1234567-a", "Id": 3})


def test_rows_parses_the_last_printed_line():
    glue = FakeGlue(
        run_statement=[{"Id": 5}],
        get_statement=[printed('a warning\n[{"desk": "fx", "trades": 3}]\n')],
    )
    rows = S.GlueSession(glue, "p1234567-a").rows("by_desk", limit=10)
    assert rows == [{"desk": "fx", "trades": 3}]
    assert ".limit(10).collect()" in glue.calls[0][1]["Code"]


def test_the_with_block_stops_the_session_on_an_error():
    glue = FakeGlue(stop_session=[{"Id": "p1234567-a"}])
    with pytest.raises(ZeroDivisionError):
        with S.GlueSession(glue, "p1234567-a"):
            1 / 0
    assert glue.calls == [("stop_session", {"Id": "p1234567-a"})]


def test_stop_ignores_a_session_no_longer_running():
    glue = FakeGlue(stop_session=[client_error("IllegalSessionStateException", "StopSession")])
    S.GlueSession(glue, "p1234567-a").stop()


def test_stop_raises_a_refusal():
    glue = FakeGlue(stop_session=[client_error("AccessDeniedException", "StopSession")])
    with pytest.raises(S.ClientError):
        S.GlueSession(glue, "p1234567-a").stop()


def test_attach_requires_a_ready_session():
    glue = FakeGlue(get_session=[session_answer("STOPPED")])
    with pytest.raises(SystemExit, match="STOPPED"):
        S.GlueSession.attach(glue, "p1234567-a")


def test_load_values_names_what_is_missing(tmp_path):
    path = tmp_path / "space_values.json"
    path.write_text('{"REGION": "us-west-2"}', encoding="utf-8")
    with pytest.raises(SystemExit, match="PROJECT_ID"):
        S.load_values(path)
