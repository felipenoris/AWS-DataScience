"""The project's Glue interactive sessions, and stopping one.

    /opt/awsds/venv/bin/python sessions.py                 # list them, the newest first
    /opt/awsds/venv/bin/python sessions.py stop ID [ID...]  # stop the ones named

A session bills while it lives, idle time included, and `make status` on the laptop does not see one. A
notebook kernel that died, or a script killed before its `finally`, leaves its session running until its
idle timeout. This lists every session whose id begins with the project's id, the form this example and
the notebook magic both give their sessions, with what each consumed. DPUSeconds reads 0.0 when a session
stops and is filled in later; it is what the bill charges (`SUP-368` in docs/AWS_SUPPLEMENT.md).
"""

from __future__ import annotations

import argparse
import sys

from botocore.exceptions import ClientError
from session import client, load_values, refusal


def project_sessions(glue, project_id: str) -> list[dict]:
    """Every session ListSessions returns whose id begins with `<project id>-`, the newest first.

    ListSessions answers a page at a time: a `NextToken` in the answer asks for another call carrying it.
    """
    sessions, token = [], None
    while True:
        page = glue.list_sessions(**({"NextToken": token} if token else {}))
        sessions += [s for s in page.get("Sessions", []) if s["Id"].startswith(f"{project_id}-")]
        token = page.get("NextToken")
        if not token:
            break
    return sorted(sessions, key=lambda s: s.get("CreatedOn") or 0, reverse=True)


def describe(session: dict) -> str:
    created = session.get("CreatedOn")
    created = created.strftime("%Y-%m-%d %H:%M UTC") if hasattr(created, "strftime") else "?"
    workers = f"{session.get('NumberOfWorkers', '?')} x {session.get('WorkerType', '?')}"
    dpu_hours = (session.get("DPUSeconds") or 0.0) / 3600
    return (
        f"{session['Id']}\n"
        f"    {session.get('Status')}, created {created}, Glue {session.get('GlueVersion', '?')}, "
        f"{workers}, idle timeout {session.get('IdleTimeout', '?')} min\n"
        f"    ran {session.get('ExecutionTime', 0)} s, {dpu_hours:.4f} DPU-hours billed so far"
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("action", nargs="?", choices=["list", "stop"], default="list")
    parser.add_argument("ids", nargs="*", metavar="ID", help="the sessions to stop")
    args = parser.parse_args()

    values = load_values()
    glue = client(values)
    prefix = f"{values['PROJECT_ID']}-"
    try:
        if args.action == "list":
            sessions = project_sessions(glue, values["PROJECT_ID"])
            for session in sessions:
                print(describe(session))
            print(f"{len(sessions)} sessions of project {values['PROJECT_ID']}")
            return 0
        failed = 0
        for session_id in args.ids:
            if not session_id.startswith(prefix):
                print(f"{session_id}: not this project's (its id would begin with {prefix})")
                failed += 1
                continue
            try:
                glue.stop_session(Id=session_id)
                print(f"{session_id}: stopping")
            except ClientError as error:
                print(f"{session_id}: {refusal(error)}")
                failed += 1
        return 1 if failed else 0
    except ClientError as error:
        print(refusal(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
