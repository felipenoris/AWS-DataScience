"""What the tests share: the space's values, read in no space, and a boto3 client double."""

from __future__ import annotations

import io
from typing import Any

from botocore.exceptions import ClientError

# The shape of space_values.json, with the one account id the identifier hook allows.
VALUES = {
    "REGION": "us-west-2",
    "ACCOUNT_ID": "000000000000",
    "PROJECT_ROLE_NAME": "datazone_usr_role_p1_e1",
    "PROJECT_ID": "p1",
    "DOMAIN_ID": "dzd_d1",
    "PROJECTS_BUCKET": "awsds-sandbox-smus-projects",
    "PROJECT_SG": "sg-0",
    "SUBNET_AZ1": "subnet-a",
    "SUBNET_AZ2": "subnet-b",
}
SHARED = "s3://awsds-sandbox-smus-projects/dzd_d1/p1/shared/"

# The example's keys in the project bucket, and a part file as Spark writes the sample's result.
PREFIX = "dzd_d1/p1/shared/space-glue-job/"
INBOX = PREFIX + "inbox/"
TARGET = PREFIX + "outbox/notional_by_desk/"
SPARK_OUTPUT = """desk,trades,quantity,notional
credit,3,120,11953.50
fx,3,1050,2222.00
rates,4,360,35675.00
"""


class FakeClient:
    """A boto3 client double. Each call is recorded as (method, kwargs) and answered from `answers`,
    keyed by method name: an exception is raised, a callable is called with the kwargs, a list gives
    one entry per call, and any other value is returned. A method with no answer returns {}."""

    def __init__(self, service: str, **answers: Any) -> None:
        self.service = service
        self.answers = answers
        self.calls: list[tuple[str, dict]] = []

    def __getattr__(self, method: str):
        if method.startswith("_"):
            raise AttributeError(method)

        def call(**kwargs: Any) -> Any:
            self.calls.append((method, kwargs))
            answer = self.answers.get(method, {})
            if isinstance(answer, list):
                answer = answer.pop(0)
            if isinstance(answer, BaseException):
                raise answer
            if callable(answer):
                return answer(**kwargs)
            return answer

        return call

    def methods(self) -> list[str]:
        return [method for method, _ in self.calls]

    def kwargs(self, method: str) -> list[dict]:
        return [kwargs for name, kwargs in self.calls if name == method]


def client_error(code: str, operation: str, message: str = "a message") -> ClientError:
    return ClientError({"Error": {"Code": code, "Message": message}}, operation)


def body(text: str) -> dict:
    """A GetObject answer: its Body is read once, as botocore's stream is."""
    return {"Body": io.BytesIO(text.encode("utf-8"))}


def bucket_with(objects: dict[str, str]) -> FakeClient:
    """An S3 double holding `objects`, key to text, listed by prefix and read by key."""

    def listing(Bucket: str, Prefix: str, **kwargs: Any) -> dict:
        found = [{"Key": key, "Size": len(text)} for key, text in objects.items()]
        return {"Contents": [item for item in found if item["Key"].startswith(Prefix)]}

    return FakeClient(
        "s3",
        list_objects_v2=listing,
        get_object=lambda Bucket, Key: body(objects[Key]),
    )


def wire(monkeypatch: Any, **clients: FakeClient) -> None:
    """demo.py's clients replaced by `clients`, keyed by service name."""
    import demo

    monkeypatch.setattr(demo, "client", lambda values, task, service: clients[service])
