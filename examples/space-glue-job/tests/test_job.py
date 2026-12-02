"""GlueJobOperator's requests and their order, as job.py sends them, against client doubles."""

from __future__ import annotations

import job
import pytest
from fakes import SHARED, VALUES, FakeClient, client_error

ARN = "arn:aws:glue:us-west-2:000000000000:job/space-glue-job-p1"


def example_task() -> dict:
    return job.load_task(job.variables(VALUES))


def example_request() -> dict:
    return job.job_request(example_task())


def current_job(**changes) -> dict:
    """GetJob's answer for the job as the task describes it, with `changes` applied."""
    request = example_request()
    fields = {key: value for key, value in request.items() if key != "Tags"}
    return {"Job": {**fields, **changes}}


def test_the_request_is_the_operators() -> None:
    request = example_request()
    assert request == {
        "Name": "space-glue-job-p1",
        "Description": "The Glue job of the example space-glue-job, created and updated by its task",
        "Role": "arn:aws:iam::000000000000:role/datazone_usr_role_p1_e1",
        "ExecutionProperty": {"MaxConcurrentRuns": 1},
        "Command": {
            "Name": "glueetl",
            "ScriptLocation": f"{SHARED}space-glue-job/glue/notional_by_desk.py",
            "PythonVersion": "3",
        },
        "MaxRetries": 0,
        "GlueVersion": "6.0",
        "WorkerType": "G.1X",
        "NumberOfWorkers": 2,
        "Timeout": 15,
        "Connections": {
            "Connections": [
                "datazone-glue-network-connection-subnet-a-p1-dev",
                "datazone-glue-network-connection-subnet-b-p1-dev",
            ]
        },
        "DefaultArguments": {"--custom-logGroup-prefix": "datazone-p1-dev"},
        "Tags": {"AmazonDataZoneProject": "p1"},
    }


def test_a_bare_task_takes_the_operators_defaults() -> None:
    task = {
        "operator": job.GLUE_JOB_OPERATOR,
        "job_name": "bare",
        "script_location": "s3://bucket/script.py",
        "iam_role_arn": "arn:aws:iam::000000000000:role/r",
    }
    request = job.job_request(task)
    assert request["Description"] == "AWS Glue Job with Airflow"
    assert request["Command"] == {"Name": "glueetl", "ScriptLocation": "s3://bucket/script.py"}
    assert request["MaxCapacity"] == 10


@pytest.mark.parametrize(
    ("kwargs", "num_of_dpus", "message"),
    [
        ({"WorkerType": "G.1X"}, None, "come together"),
        ({"NumberOfWorkers": 2}, None, "come together"),
        ({"WorkerType": "G.1X", "NumberOfWorkers": 2}, 4, "both size the job"),
    ],
)
def test_the_capacity_the_operator_refuses(kwargs: dict, num_of_dpus, message: str) -> None:
    task = {**example_task(), "create_job_kwargs": kwargs, "num_of_dpus": num_of_dpus}
    with pytest.raises(ValueError, match=message):
        job.job_request(task)


def test_a_role_name_is_not_resolved() -> None:
    task = {key: value for key, value in example_task().items() if key != "iam_role_arn"}
    with pytest.raises(ValueError, match="iam_role_name"):
        job.job_request(task)


def test_the_run_carries_the_script_args_and_run_job_kwargs() -> None:
    task = {**example_task(), "run_job_kwargs": {"Timeout": 5}}
    assert job.run_request(task) == {
        "JobName": "space-glue-job-p1",
        "Arguments": {
            "--SOURCE_PATH": f"{SHARED}space-glue-job/inbox/",
            "--TARGET_PATH": f"{SHARED}space-glue-job/outbox/notional_by_desk/",
        },
        "Timeout": 5,
    }


def test_airflows_own_fields_are_ignored() -> None:
    assert job.ignored(example_task()) == ["retries"]


def test_a_free_name_is_created() -> None:
    glue = FakeClient("glue", get_job=client_error("EntityNotFoundException", "GetJob"))
    done = job.put_job(glue, example_request(), True, ARN, out=lambda line: None)
    assert done == "created"
    assert glue.methods() == ["get_job", "create_job"]
    assert glue.kwargs("create_job") == [example_request()]


def test_any_other_answer_to_the_read_ends_the_task() -> None:
    # SUP-267: a project role without GetAGlueJobNoProjectHolds is refused here, before CreateJob.
    glue = FakeClient("glue", get_job=client_error("AccessDeniedException", "GetJob"))
    with pytest.raises(Exception, match="AccessDeniedException"):
        job.put_job(glue, example_request(), True, ARN, out=lambda line: None)
    assert glue.methods() == ["get_job"]


def test_an_existing_job_is_kept_without_update_config() -> None:
    glue = FakeClient("glue", get_job=current_job(Timeout=50))
    assert job.put_job(glue, example_request(), False, ARN, out=lambda line: None) == "kept"
    assert glue.methods() == ["get_job"]


def test_a_job_that_differs_is_updated_without_name_and_tags() -> None:
    glue = FakeClient(
        "glue",
        get_job=current_job(Timeout=50),
        get_tags={"Tags": {"AmazonDataZoneProject": "p1"}},
    )
    lines: list[str] = []
    assert job.put_job(glue, example_request(), True, ARN, out=lines.append) == "updated"
    assert glue.methods() == ["get_job", "get_tags", "get_job", "update_job"]
    update = glue.kwargs("update_job")[0]
    assert update["JobName"] == "space-glue-job-p1"
    assert "Name" not in update["JobUpdate"] and "Tags" not in update["JobUpdate"]
    assert update["JobUpdate"]["Timeout"] == 15
    assert lines[-1] == "  Timeout differ: UpdateJob space-glue-job-p1"


def test_a_job_that_matches_is_left_alone() -> None:
    glue = FakeClient(
        "glue", get_job=current_job(), get_tags={"Tags": {"AmazonDataZoneProject": "p1"}}
    )
    assert job.put_job(glue, example_request(), True, ARN, out=lambda line: None) == "unchanged"
    assert "update_job" not in glue.methods()


def test_tags_are_reconciled_by_arn_before_the_update() -> None:
    glue = FakeClient(
        "glue",
        get_job=current_job(),
        get_tags={"Tags": {"AmazonDataZoneProject": "old", "extra": "x"}},
    )
    assert job.put_job(glue, example_request(), True, ARN, out=lambda line: None) == "tagged"
    assert glue.kwargs("tag_resource") == [
        {"ResourceArn": ARN, "TagsToAdd": {"AmazonDataZoneProject": "p1"}}
    ]
    assert glue.kwargs("untag_resource") == [{"ResourceArn": ARN, "TagsToRemove": ["extra"]}]


def test_the_run_is_started_with_its_arguments() -> None:
    glue = FakeClient("glue", start_job_run={"JobRunId": "jr_1"})
    request = job.run_request(example_task())
    assert job.start_run(glue, request, out=lambda line: None) == "jr_1"
    assert glue.kwargs("start_job_run") == [request]


def run_reading(state: str, **fields) -> dict:
    return {"JobRun": {"Id": "jr_1", "JobRunState": state, **fields}}


def test_the_wait_reads_until_a_final_state_and_prints_each_change() -> None:
    states = ["STARTING", "STARTING", "RUNNING", "SUCCEEDED"]
    glue = FakeClient("glue", get_job_run=[run_reading(state) for state in states])
    sleeps: list[float] = []
    ticks = iter(range(0, 100, 6))
    lines: list[str] = []
    run = job.wait_for_run(
        glue,
        "space-glue-job-p1",
        "jr_1",
        sleep=sleeps.append,
        clock=lambda: next(ticks),
        out=lines.append,
    )
    assert run["JobRunState"] == "SUCCEEDED"
    assert sleeps == [6, 6, 6]
    assert [line.split()[-1] for line in lines] == ["STARTING", "RUNNING", "SUCCEEDED"]
    assert all(
        kwargs == {"JobName": "space-glue-job-p1", "RunId": "jr_1", "PredecessorsIncluded": True}
        for kwargs in glue.kwargs("get_job_run")
    )


def test_error_ends_the_wait_where_the_operator_polls_on() -> None:
    glue = FakeClient("glue", get_job_run=[run_reading("ERROR", ErrorMessage="boom")])
    run = job.wait_for_run(glue, "j", "jr_1", sleep=lambda s: None, out=lambda line: None)
    assert run["JobRunState"] == "ERROR"


def test_the_summary_reads_app_etls_measured_run() -> None:
    # The app-etl transform run in Staging on 2026-10-19: 131 s on two G.1X workers, 262 DPU-seconds.
    lines = job.summary(
        {"Id": "jr_1", "JobRunState": "SUCCEEDED", "ExecutionTime": 131, "MaxCapacity": 2.0}
    )
    assert lines == [
        "run jr_1: SUCCEEDED",
        "  ExecutionTime 131 s x MaxCapacity 2 DPU = 262 DPU-seconds",
    ]


def test_the_log_groups_follow_the_prefix() -> None:
    assert job.log_groups(example_request()) == {
        "output": "datazone-p1-dev/output",
        "error": "datazone-p1-dev/error",
    }
    assert job.log_groups({})["output"] == "/aws-glue/jobs/output"
    assert job.log_groups({}, {"--custom-logGroup-prefix": "run"})["error"] == "run/error"


def test_the_log_is_read_to_the_token_that_repeats() -> None:
    pages = [
        {"events": [{"message": "a\n"}, {"message": "b"}], "nextForwardToken": "f/1"},
        {"events": [{"message": "c"}], "nextForwardToken": "f/2"},
        {"events": [], "nextForwardToken": "f/2"},
    ]
    logs = FakeClient("logs", get_log_events=pages)
    assert job.log_lines(logs, "g/output", "jr_1-driver") == ["a", "b", "c"]
    assert [kwargs.get("nextToken") for kwargs in logs.kwargs("get_log_events")] == [
        None,
        "f/1",
        "f/2",
    ]


def test_the_newest_run_is_the_first_one() -> None:
    glue = FakeClient("glue", get_job_runs={"JobRuns": [{"Id": "jr_2"}, {"Id": "jr_1"}]})
    assert job.latest_run_id(glue, "j") == "jr_2"
    assert glue.kwargs("get_job_runs") == [{"JobName": "j", "MaxResults": 1}]


def test_a_job_with_no_run_says_so() -> None:
    with pytest.raises(ValueError, match="has no run"):
        job.latest_run_id(FakeClient("glue", get_job_runs={"JobRuns": []}), "j")


def test_a_refusal_prints_the_operation_the_code_and_the_message() -> None:
    err = client_error("AccessDeniedException", "GetJob", "no identity-based policy allows")
    assert job.refusal(err) == "GetJob: AccessDeniedException: no identity-based policy allows"
