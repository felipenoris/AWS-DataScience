"""A Spark prompt in a space's terminal: each statement typed runs on a Glue interactive session.

    /opt/awsds/venv/bin/python shell.py                         # start a session with the job preset
    /opt/awsds/venv/bin/python shell.py --preset fine-grained   # or with the fine-grained preset
    /opt/awsds/venv/bin/python shell.py --session-id ID         # take up a session already READY

The prompt reads input as Python's own prompt does: a line that completes a statement is sent at once,
and a block (for, def, with) is sent at the empty line that ends it. `spark` is defined. Printed output
comes back; whether a bare expression's value does is not measured, so type `print(df.count())`.

    :quit     stop the session and leave; Ctrl-D does the same
    :detach   leave and keep the session running; its id is printed for --session-id
    :help     this text
    Ctrl-C    cancel the statement running, or discard the lines typed so far
"""

from __future__ import annotations

import argparse
import codeop
import sys

from botocore.exceptions import ClientError
from session import (
    PRESETS,
    GlueSession,
    StatementError,
    client,
    create_request,
    load_values,
    refusal,
)

COMMANDS = (":quit", ":detach", ":help")


def is_complete(source: str) -> bool:
    """Whether `source` is a whole statement, by the rule of Python's interactive prompt.

    codeop answers None while more lines are needed: an open bracket, a block header, a block that no
    empty line has closed yet. A syntax error raises, and the lines are discarded before anything is sent.
    """
    return codeop.compile_command(source, "<shell>", "single") is not None


def read_statement() -> str:
    """The next statement or command typed; EOFError on Ctrl-D, KeyboardInterrupt on Ctrl-C."""
    lines: list[str] = []
    while True:
        line = input("  ...> " if lines else "spark> ")
        if not lines and line.strip() in COMMANDS:
            return line.strip()
        if not lines and not line.strip():
            continue
        lines.append(line)
        source = "\n".join(lines)
        try:
            if is_complete(source):
                return source
        except (SyntaxError, OverflowError, ValueError) as error:
            print(f"not sent, {type(error).__name__}: {error}")
            lines = []


def show_error(error: StatementError) -> None:
    """The remote traceback, as the driver formatted it, then the exception's name and message."""
    for line in error.traceback:
        print(line.rstrip("\n"))
    print(f"{error.name}: {error.value}")


def repl(session: GlueSession) -> bool:
    """Read, send, print, until :quit or :detach; True when the session is to keep running."""
    print(f"session {session.id} READY; :help for the commands")
    while True:
        try:
            source = read_statement()
        except EOFError:
            print()
            return False
        except KeyboardInterrupt:
            print("\ndiscarded")
            continue
        if source == ":quit":
            return False
        if source == ":detach":
            return True
        if source == ":help":
            print(__doc__)
            continue
        try:
            output = session.run(source)
        except StatementError as error:
            show_error(error)
            continue
        except KeyboardInterrupt:
            print("\ncancelled")
            continue
        if output:
            print(output.rstrip("\n"))


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--preset", choices=PRESETS, default="job", help="session.py, preset()")
    parser.add_argument("--session-id", help="a READY session to take up instead of starting one")
    args = parser.parse_args()

    values = load_values()
    glue = client(values)
    try:
        if args.session_id:
            session = GlueSession.attach(glue, args.session_id)
        else:
            request = create_request(values, args.preset)
            print(
                f"starting {request['Id']} ({args.preset}): PROVISIONING until the workers are up"
            )
            session = GlueSession.start(glue, request)
    except ClientError as error:
        print(refusal(error), file=sys.stderr)
        return 1

    keep = False
    try:
        keep = repl(session)
    except ClientError as error:
        print(refusal(error), file=sys.stderr)
        return 1
    finally:
        if keep:
            print(
                f"left running: shell.py --session-id {session.id}, or sessions.py stop {session.id}"
            )
        else:
            session.stop()
            print(f"stopped {session.id}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
