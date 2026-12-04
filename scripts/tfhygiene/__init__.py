"""Hygiene over the Terraform trees: convention greps, policy JSON, backend literals, HCL.

The library behind ``slices.py``, ``check-tf-conventions.py``, ``check-iam-wildcards.py``,
``gen-backend-hcl.py``, ``gen-tfvars.py``, ``check-ou-coverage.py`` (its authored-map half),
``check-index.py``, ``check-sg-descriptions.py``, ``check-bedrock-descriptions.py``,
``check-gitlab-pins.py``, ``deploy-application.py`` and ``model-chain.py``, among others:

    scan         collect ``.tf`` files with ``.terraform/`` pruned, and the comment-aware
                 line scanner the convention checks share
    policydoc    what plays the part of a ``Sid`` per policy type, and the statement walk
                 the wildcard check judges one statement at a time
    backend      the account-folder -> <env> name-token vocabulary and the one place that
                 knows how to write a slice's ``backend.hcl`` and its
                 ``terraform.auto.tfvars`` - the two files a slice cannot interpolate its
                 way to, written from one table so they cannot disagree
    attachments  the authored per-OU attachment map, loaded and shape-checked
    hcl          a reader of HCL native syntax: a file's blocks and arguments, and which parts
                 of a string argument are literal text
    layers       which slice belongs to which D11 lifecycle layer: the table ``make up``,
                 ``make down`` and ``make status`` read
    states       a slice's state, read from its state object as the caller's AWS profile
    projects     a deployment project's values, read from the project itself

Nothing imported from ``awslib`` or ``repohygiene``. ``states`` and ``projects`` call the aws CLI
as the caller's profile; everything else makes no AWS call and starts no subprocess, reading files
it is given and returning data. Exit codes and report text belong to the scripts.
"""
