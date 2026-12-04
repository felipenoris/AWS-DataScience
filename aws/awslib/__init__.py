"""Shared plumbing for the read-only snapshot scripts in ``aws/``.

    context    where am I - repository root, output directory, the CloudShell fallback
    awscli     the ``aws`` CLI as a subprocess: profile/region handling, capture, tolerate
    report     the report file: headers, exact ``column -t`` tables, the failed-calls log
    profiles   which awsds-* profiles exist, and which of them authenticate right now
    cidr       IPv4 CIDR overlap, needed by the networking scripts
    policydoc  what plays the part of a ``Sid`` in each of the four policy types
    cmdline    the command line: ``-h``/``--help`` and an unknown option exit before any call
    flowrole   EXC-27: the role a Bedrock IDE flow environment creates, judged by its shape
    bedrockscope
               the Bedrock scope, read out of the SCP that declares it
    inferenceprofiles
               Bedrock inference profiles by type, and what an application profile copies
    devenvrecipe
               the house image's recipe, read from this repository's copy under ``gitlab/``

Nothing imported from here creates, updates or deletes anything in AWS. The one write this
package performs is the report file under ``aws/output/``, which is untracked.

The package lives inside ``aws/`` rather than in a top-level lib so the scripts keep working in
CloudShell, where uv does not exist and the fallback is the system interpreter
(``python3 aws/<script>.py -``). Python puts the script's own directory on ``sys.path``, so a
package sitting beside the scripts is importable with no environment at all; it must therefore
not grow an import from ``scripts/`` (the hygiene packages) or any third-party dependency.
"""
