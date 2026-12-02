"""The space's values with placeholder identifiers, and a Glue client double checked against botocore's model."""

from __future__ import annotations

import botocore.session
import pytest
from botocore import xform_name
from botocore.exceptions import ClientError
from botocore.validate import validate_parameters

VALUES = {
    "REGION": "us-west-2",
    "ACCOUNT_ID": "000000000000",
    "PROJECT_ROLE_NAME": "datazone_usr_role_p1234567_e7654321",
    "PROJECT_ID": "p1234567",
    "DOMAIN_ID": "dzd_example",
    "PROJECTS_BUCKET": "example-projects-bucket",
    "SUBNET_AZ1": "subnet-0aaaaaaaaaaaaaaaa",
    "SUBNET_AZ2": "subnet-0bbbbbbbbbbbbbbbb",
}

MODEL = botocore.session.get_session().get_service_model("glue")
OPERATIONS = {xform_name(name): name for name in MODEL.operation_names}


def client_error(code: str, operation: str) -> ClientError:
    return ClientError({"Error": {"Code": code, "Message": f"{code} for the test"}}, operation)


class FakeGlue:
    """A Glue client double.

    Each call is validated against the input shape of botocore's Glue model, the check the real client
    makes before it sends a request, then recorded in `calls` and answered with the next scripted answer
    for its method. An answer that is an exception is raised.
    """

    def __init__(self, **answers):
        self.answers = {method: list(scripted) for method, scripted in answers.items()}
        self.calls: list[tuple[str, dict]] = []

    def __getattr__(self, method: str):
        operation = MODEL.operation_model(OPERATIONS[method])

        def call(**params):
            validate_parameters(params, operation.input_shape)
            self.calls.append((method, params))
            answer = self.answers[method].pop(0)
            if isinstance(answer, BaseException):
                raise answer
            return answer

        return call

    def methods(self) -> list[str]:
        return [method for method, _ in self.calls]


@pytest.fixture
def values() -> dict:
    return dict(VALUES)


@pytest.fixture(autouse=True)
def no_waiting(monkeypatch):
    """Polling sleeps nowhere in the tests."""
    import session

    monkeypatch.setattr(session.time, "sleep", lambda seconds: None)
