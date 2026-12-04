# Lessons carried forward

These are findings from the planning period that re-reading the plan will not give back. Add to this
list only what would otherwise be relearned the hard way.

Read it before planning, reviewing, or settling a decision. `CLAUDE.md` carries the titles so a lesson
can be recognised without opening this file, with a table of them by situation; the reasoning that makes
each one usable is here.

Lessons 1 to 60 are numbered list items and the later ones are `## Lesson N` headings, so one lesson is
found with `grep -n -E '^47\. |^## Lesson 47 ' docs/plan/lessons.md` and read from that line.

---

1. **A copy of governed data landing somewhere less governed is not a hole to be closed.** It is a
   property of every SageMaker installation, not something D18 introduced. The control is the data
   perimeter (`docs/plan/architecture.md` §4.2), which stops the copy leaving the organization;
   preventing the copy was never the control. The first answer given on this treated it as a newly
   opened gap.
2. **A stand-in that shares an account with the thing it de-risks proves nothing about permissions.** A
   `staging` Glue namespace *inside* Production was once invented to substitute for a Staging account: it
   shared an IAM surface and a blast radius with its own subject, so it could catch a schema error and
   never a permission error — which is the failure class a cross-account promotion actually produces.
   That is why D20 exists.
3. **When a decision moves a resource across an account boundary, re-check every condition that
   referenced it — especially conditions pointing at ephemeral things.** This nearly shipped: Stage 5a
   pinned the Data Governance bucket policies to the consumers' `aws:SourceVpce`, but interface endpoints
   are `[E]` (new IDs on every `make up`) and since D22 live in a *different* account, so nothing would
   ever repair them. Anchor on the `[P]` S3 **gateway** endpoint, or on `aws:SourceVpc`.

    Its quieter half, measured 2026-09-06 and written out as Lesson 48: the resource
    need not move at all — its **name** moving is enough, when another account resolves it by
    tag, alias or path rather than by id. Stage 6c step 1.1 re-labelled a VPC, every id was
    unchanged, its gate passed, and two other accounts broke until somebody ran a plan in one
    of them.

4. **State that lives only inside an `[E]` resource is this design's recurring failure mode**
   (`docs/plan/conventions.md` §5.1 rule 2). Three hits already — EFS, the Studio domain, MWAA's
   metadata database — and it will recur for every stateful service considered for the `make up`/`make
   down` cadence. Check it before adopting one.
5. **An intention is not a control.** "No compute in Data Governance" was written down for a whole
   revision before anyone noticed the `Data` OU SCP never denied Glue jobs (D25). Likewise the three Lake
   Formation shares assumed organization-wide RAM sharing and cross-account version 3+ that no stage
   enabled — and their absence makes a share fail *silently*, the grant succeeding while the resource
   never appears. For every stated property, name the policy line that enforces it. A naming rule is a
   stated property too: `conventions.md` has recorded since 2026-08-16 that Parameter Store refuses
   `/awsds/…` and that a project parameter takes `/datascience/<env>/…`. Stage 19's release F named its
   stage-variables parameter `/awsds/<env>/applications/<app>/stage-variables` after the `awsds-` resource
   names (2026-11-12), every plan and lint passed, and the first write, `v0.5.1`'s `staging-deploy` on
   2026-11-16, was refused past the gate (`SUP-067`). The rename cost a module tag, three applies and a
   merge. A convention nothing checks is an intention; a lint over the names the code writes is its control.
6. **Prices are measured, not reasoned.** The AWS Price List bulk API
   (`pricing.us-east-1.amazonaws.com/offers/v1.0/aws/<service>/current/<region>/index.json`) is public,
   needs no credentials, and answers in seconds what the pricing pages answer in paragraphs. It is also
   how a *missing component* was found rather than a price difference — CodeArtifact does not exist in
   `sa-east-1` — which the Region check done by reading had missed. `docs/PRICING.md` is built this way.
7. **A rejected-on-cost option goes stale in the direction that flatters the rejection.** The D7 table
   ruled MWAA out on a standing-cost floor that `mw1.micro` and MWAA Serverless had since removed.
   Re-check the price and the shape of any service the plan rejected on cost before acting on it. The
   same pattern closed D26 a day later: Unified Studio was rejected partly for having no IaC path, and
   official Terraform support had arrived (2026-07) before the rejection was ever acted on.
8. **When the classic `aws` provider lacks a resource, check the CloudFormation registry and `awscc`
   before declaring a Terraform gap.** `AWS::MWAAServerless::Workflow` existed, and `awscc` exposes
   every registry type mechanically — the "open issue, no branch" on the classic provider was the wrong
   place to look. The `aws-ia` Unified Studio module itself splits the same way: domain via `aws`,
   projects and blueprints via `awscc`.
9. **The axis question applies to people as well as to resources.** The same pass that moved the domain
   onto the ownership axis split the `Manager` persona along it: **Deployment Manager** (lifecycle —
   approves releases) and **Governance Manager** (ownership — approves data access). This had been
   written into `docs/plan/institutional-delta.md` as "what an institution would do, notational here" a
   few hours earlier, and that was wrong: with one persona, a single human writes a job that reads
   restricted data, approves its release and approves its access to that data. Three acts, one
   signature. Never assign one person to both groups. The related trap: the governance manager must not
   have blanket read on the data they gate — an approver who can already read everything is not
   exercising a control.
10. **Before placing a new resource in an account, ask which axis it is on — and check whether a
   *registry* is being confused with a *runtime*.** D26's first draft put the Unified Studio domain in
   Development because that is where people work. Wrong: a domain holds projects, profiles, blueprints
   and the catalog, while blueprints provision the compute into whichever account the profile names. It
   is an ownership-axis resource and belongs with the catalog it governs (which is also what makes
   subscription fulfilment a *local* Lake Formation grant). The recurring symptom of getting this wrong
   is the question "so is that a production account?" — the honest answer is that off-axis accounts are
   not production, they are cross-cutting, and some of them are high blast radius instead.
11. **A decision that changes *who authors* an IAM policy invalidates every claim made about that policy.**
   Lesson 3 is about resources crossing an account boundary; this is the same failure one level up. D13's
   entire force is "the execution role holds no S3 on registered prefixes" — a sentence that was true
   because *we wrote the role*. D26 handed role authorship to a blueprint and nobody re-read D13 for a
   whole revision. The general form: when adopting a managed or opinionated service, list which resources
   it will now create on your behalf, and re-read every decision whose enforcement depends on one of them.
   INT-15 exists because of this.
12. **An edition or tier limit can reach a load-bearing control, not just a convenience.** The plan caught
   that GitLab CE lacks SAML group sync and correctly filed it as an annoyance. It did not notice that the
   *approval gate* — the thing D20's entire argument rests on — is the same kind of paid feature, so the
   lab's gate constrains "who can push a protected tag" rather than "who approves this release". Check the
   tier of every product feature a *control* depends on, separately from the features the workflow merely
   prefers.
13. **A verification command that returns empty on both success and failure is not a verification.** Stage
   1d's deliverable (Stage 1b's, when it was written) proposed `aws ram get-resource-share-associations`
   as the proof that organization-wide sharing was enabled; with no share yet created it returns an
   empty list in both cases. This is the detection-side twin of Lesson 5: an intention is not a control,
   and a command that cannot fail is not a check. Before writing a deliverable, ask what its output
   looks like when the thing is *broken*.
14. **A condition that has to appear in N places by hand is a control that will be missing from one of
   them.** The case that produced this was D30's blanket carve-out — a principal exempt from every custom
   `Deny`, which meant the *same condition* had to appear in every statement, and a set where three
   policies carry it and the fourth does not is one nobody can reason about, with no error to say which.
   **D30 was later reverted, and the lesson outlived it**, in two parts that apply to any policy set: any
   condition that must appear in N places gets **generated, not typed** — which is what forced the SCPs
   into Terraform, a gap that had sat unowned since Stage 1b was written and which is still the right call
   without the carve-out; and any ARN condition gets an **enumerated list, never a wildcard account**,
   because `arn:aws:iam::*:role/x` means "anyone who can create a role named x, anywhere". Both traps are
   invisible in a `plan` and cheap in CI. The per-function carve-outs the design still has (D26, D27) are
   subject to both.
15. **An adopted-against-advice decision is undone by *delivery*, not by re-argument — and a revision
   trigger written about operating something cannot fire while you are still building it.** D30 was
   recommended against, adopted anyway for reasons that held at the time, and reverted the same day. What
   reversed it was not the original argument being re-run: it was a review finding that the role could not
   be placed where its own justification needed it (the SCPs had moved to the Identity account in the same
   pass, and that was one of the two accounts the delivery mechanism could not reach). Three things to
   carry:
   - **Write the trade-off into the decision rather than re-arguing it**, and then spend the effort on the
     mitigations — that part was right, and it is what makes a decision inspectable later.
   - **Then check that the thing can actually be built where the argument needs it.** "Is this a good
     idea?" and "can this be delivered to the place that justifies it?" are different reviews, and the
     second one is the one that was missing.
   - **Write revision triggers that can fire during construction.** D30's were "a second person gains
     access" and "the role is assumed for something other than repairing a policy" — both about operating
     it, so neither could catch a defect in scoping it. Add at least one trigger of the form "if the thing
     turns out not to exist where X assumes it does".
16. **A manual step delegated to a console wizard is only as specified as the fields it names — and an
   unnamed field that grants permissions is a permission decision made by whoever is at the keyboard.**
   This one was caught by execution rather than by review. Stage 1a step 4 read "create the accounts
   through Account Factory, using the e-mails in `secrets/emails.md`" — complete-sounding, and wrong: the
   wizard asks for a **second** address under **Access configuration**, and AWS's wording for it is that
   the user *"will have administrative access to the account you're provisioning"*. The plan named one
   e-mail and the form has two, so the obvious answer — reuse the account's own address — would have made
   a root e-mail a federated administrator on every vended account, two steps before the same stage
   removes root credentials centrally. D32 settles the value. The general form: for every manual step,
   write down every required field and the value it takes, not only the fields the plan already has an
   opinion about. The unnamed ones do not stay unanswered; they get answered by whoever is executing, at
   the moment they least want to be designing identity. The tell is a step whose verb is "create X
   **using** Y" — `using` almost always hides a form.
   A later instance, 2026-11-22 (Stage 17 7.4, `SUP-418`): the step named an automatic evaluation of Haiku 4.5
   by its task, metric and dataset, and not the form's *Inference configurations*. That panel always sends
   Temperature and Top P, a cleared Top P returns to 0.5, and Claude Haiku 4.5 refuses the two together, so
   the unnamed field made the named model impossible. The same step named a PII filter for the guardrail, a
   field the IDE's form does not have. SMUS's guardrail page lists two policies, content filters and denied
   topics. Both were readable before the sitting.
17. **A service that "sets itself up" creates principals nobody chose — enumerate them before the next
   step depends on one.** Lesson 16 is about fields a wizard *asks* about; this is the class it does not
   cover, because the wizard never asks. Enabling Control Tower created an Identity Center user,
   `AWS Control Tower Admin`, holding administrative access to the Management account under the root
   account's e-mail address — the collision D32 refuses for vended accounts, arrived at from the other
   side, and it surfaced only because an invitation e-mail landed in an inbox. Its twin finding is the
   opposite shape: the root user, which had done every step so far, cannot use Account Factory at all
   (documented), so a step written as "create the accounts through Account Factory" was not executable by
   the identity that was executing the stage. The general form: after enabling any service that provisions
   identity or federation, list the principals that now exist and ask of each one *which of this plan's
   personas is it* — the honest answer is often "none, and it is an administrator". And for any manual
   step, say which identity performs it, not only what it does; "whoever has the console" is not an
   identity, and the console the previous step accepted is not evidence about the next one. D33 settles
   both halves.
   The expensive part is downstream. Stage 1a step 3 described what Control Tower creates on the *account*
   axis — the Organization, Log Archive, Audit, CloudTrail, Config — and said nothing on the *identity*
   axis. So two later steps were written against a state that was never going to hold: 1b step 2 said
   "create the users and the groups" and 1b step 3 said "create permission sets: `AdministratorAccess`, …"
   in a directory that already contains Control Tower's groups and a permission set named
   `AWSAdministratorAccess` — four characters away, also granting administrator, and an assignment against
   the wrong one still works, so nothing would have reported it. A missing enumeration does not stay
   local: it becomes a wrong assumption in every step that reads the same resource later. When a step ends
   with "X now exists", enumerate what X *contains*, on every axis, not only the one the step was about.
18. **A policy never constrains the principal that authors it.** Lesson 11 says that changing *who
   authors* an IAM policy invalidates every claim made about that policy; this is the same fact from the
   other side, and it holds permanently rather than being triggered by a change. Every control in this
   design — the two approvers' denials, the derived zone's CMK, the OU policy sets, the permissions
   boundaries — is written by the infrastructure user and applied under its credentials. "Can a data
   scientist read the derived zone?" has an answer; the same question about the identity that owns the key
   policy does not, and it went unasked until someone read `docs/ORGANIZATION.md` and noticed that the
   persona with the thinnest description was the one holding administrator everywhere. The general form:
   for each control, name the principal that authors it, exclude that principal from the claim, and ask
   what is *left* holding it. The answer is almost always detective — a log that principal cannot edit, an
   alarm on the membership that would grant the reach, an object lock its own administrator cannot lift —
   so enumerate those three rather than attempt a preventive control the author would simply rewrite. The
   tell is a separation-of-duties table whose rows are all *approvers*: the builder is missing because the
   table was written about approval and the builder does not approve. The related tell, cheaper to spot:
   the persona with the shortest section in the document is usually the one with the widest reach, because
   reach that nobody had to argue for is reach nobody wrote down.
19. **A blocking input has to be re-checked against the requirement it actually serves, not against the
   mechanism that was chosen for it.** D15 needed *a certificate a client would trust*. The mechanism
   chosen was *a public domain*, and from then on the plan tracked the mechanism: "the domain name" sat
   for weeks as the one input needed from the user, blocking Stage 7, listed in `CLAUDE.md`, in
   `open-questions.md` and in two stage files. It survived because it was never re-derived — nobody asked
   again what the certificate was *for*, and the answer, once asked, was "three clients we build
   ourselves", which needs no public trust chain at all. The trigger that exposed it was unrelated:
   `CLAUDE.md` gained a line saying GitLab is intranet-only, and the mechanism's premise went with it. The
   general form: when a requirement is restated — especially when it is *narrowed* — walk the decisions
   downstream of it and ask which of them were solving the old, wider version. The second half deserves
   the same attention: deferring the mechanism improved the design rather than merely postponing it,
   because a public certificate publishes its names to Certificate Transparency logs. A prerequisite that
   has quietly become optional is usually also carrying a cost nobody has priced, since nothing was
   forcing anyone to look at it.

20. **When several policies deny the same call, only one of them is proven — the others are attached, not
   exercised.** Stage 1c step 7.6 parked all four per-OU documents on `Policy Test` at once and ran the
   battery there. Every probe was denied and every denial named a policy id in the API error itself, so the
   run looked complete. It was not: `awsds-org-scp-ou-interactive`'s two actions are also denied by the
   `Workloads` document and matched by the `Identity` document's `sagemaker:Create*`, and AWS names one
   matching policy — so that document decided nothing, and a document that never decides is a document
   whose condition, `Sid` and action spelling have never been evaluated. The tell is cheap and worth
   looking for by name: a candidate that appears in *no* probe's attribution column. The fix is not more
   probes but the right target — moved to `Interactive`, where nothing else denies `CreateNotebookInstance`,
   it was proven in one call. The general form: overlapping denies compose into a *result* that is
   indistinguishable from any one of them working, which is Lesson 13's shape moved from the verification
   into the policy set, and the same argument applies to a deny you inherit from the root while testing an
   OU-level candidate. The composed run was still worth running: the *must still succeed* half only gets
   stricter under composition, and the denial message naming the policy id is what let the gap be spotted
   at all rather than assumed away.
   A second instance arrived at 7.7, where the attribution answered a question nobody had asked.
   `Sandboxes` was given its own enabled control, and the probe run
   in `awsds-infra-sandbox-1` came back denied — naming `Interactive`'s policy, not the new one. The
   question under test was *is this nested OU a registered target*, and what the probe measured was
   *coverage*, which inheritance had already guaranteed and which would have looked identical had the
   enablement silently failed. A probe cannot distinguish a control you just added from a deny you
   already had; the OU's attached-policy list is what answered it. Read the *configuration* when the
   question is about configuration, and keep probes for behaviour.

21. **"The service validates before authorizing" is a property of the *action*, not of the service — so a
   validation error on the first try is a reason to retry with a real id, not a result.** Stage 1c had
   already met the wall twice and generalised it one step too far: `ec2:ModifySnapshotAttribute` and
   `datazone:CreateDomain` both rejected invented inputs before authorization, so the amendment of 7.5a was
   written expecting the same of every EC2 and RDS probe. In one run, in one account, three different
   answers came back: `ec2:ExportImage` and `ec2:CreateInstanceExportTask` authorized against a malformed
   AMI id and returned the deny; `ec2:CreateStoreImageTask` rejected that same id shape and only reached
   authorization once a real public AMI was passed; `ec2:StartInstances` never reached it at any id
   length. `ec2:CreateFleet` had been predicted untestable for want of a launch template and was denied
   anyway, because `--dry-run` authorizes before resolving the template. The cost of the wrong default is
   asymmetric: recording *untested* too early leaves a statement that is in fact exercised carried in the
   notes as unproven, and the next reader either re-tests it or, worse, trusts the note and treats a live
   control as a gap. The general form: a negative result from a probe is only a result once the probe has
   been given inputs that exist — the public AMI from SSM, a subnet from `describe-subnets`, the account's
   own id in an ARN — and "the API validates first" is a claim about one API call, to be re-established
   each time rather than inherited from the last one.

22. **A control whose principal the harness cannot produce is verified by *reading* the deployed document,
   not by attempting the call — and a green battery is silent about that whole class.** Stage 1c step 7.7
   enabled `AWS-GR_RESTRICT_ROOT_USER` on `Policy Test` without `ExemptAssumeRoot`, which denies
   `sts:AssumeRoot` into every account beneath it — 1a step 6's only member-account recovery path, since
   6.4 had established that no member account holds root credentials at all. The battery ran 61 of 61 as
   expected in the same sitting and could not have found it: every principal this project can obtain is
   an Identity Center role, and the statement's condition is `ArnLike aws:PrincipalArn = arn:*:iam::*:root`,
   which no such role matches. The defect was found by reading `p-kve97k0o`. The discriminator, to apply
   while *writing* a verification rather than after: can this harness produce a principal that satisfies
   the condition? If not, the plan must state what to read and which string proves it, never what to
   attempt. Three statements in this project are already in that class — the root control
   (`aws:AssumedRoot`), the positive half of D27's catalog-maintenance carve-out (needs Stage 5a's role to
   exist), and the positive half of the `aws:PrincipalIsAWSService` guard (needs a service principal) —
   and the counter-example proves the discriminator does work: decision 7's BPA carve-out names
   `InfrastructureAccess`, a principal that *does* exist, and was measured in both directions.
   This is worse than Lesson 21 rather than a variant of it: a probe given a bad id at least
   reports `UNTESTED`, which is visible. A probe that structurally cannot exist reports nothing at all, and
   nothing reads as *fine* — the absence is indistinguishable from the case being covered. So the battery
   needs a companion list of what it cannot see, which is why
   [`docs/plan/runbooks/scp-battery.md`](runbooks/scp-battery.md) now carries one. The omission cost almost
   nothing only because of an unrelated earlier decision — with
   no root credentials anywhere, the unexempted control denied exactly and only the thing it was meant to
   exempt. That alignment was luck, not design, and will not repeat.
23. **When a managed service creates artifacts on your behalf, the container is its implementation detail —
   bind to contents, never to the id or to the job the artifact was created for.** Control Tower emits each
   enabled control as an ordinary SCP, which is what made verification (vii) readable at all. But its
   *packing* is per enablement and is not consistent: in one console session, on the same day, the two
   root-user controls were folded into the original guardrail document on `Policy Test`, `Workloads`
   and `Interactive`, and into the `CT.MULTISERVICE.PV.1` document on `Identity` (`p-fw2pctqw`) and
   `Data` (`p-pk85fvr1`). Nothing distinguished those two OUs; the same clicks produced two shapes. The
   damage is not to the controls — they all work — but to every record that named a document by its
   job: the log had those two ids written down as "the Region policy" for those OUs, and that sentence
   became half-false the moment a second control was enabled. The general form: an artifact created for
   you has an identity the service owns, may re-use, and may repack; its id, name and reason for existing
   are all outside your control, and only its *contents* are what you asserted. Read the `Sid` list.
   The tell is prose that refers to a managed document by the job it was created for rather than by
   what is in it — and the same caution applies to anything else a service names for you, from
   `AWSReservedSSO_*` role suffixes to service-linked roles.
24. **A harness authenticates through the mechanism it is measuring, so the one result it cannot report is
   a failure of that mechanism — and the defence built for the benign version of that failure is what
   hides the serious one.** On 2026-08-14 `awsds-org-rcp-perimeter` was attached to the root with an STS
   statement naming `sts:AssumeRoleWithSAML` and `sts:TagSession`. Those are the only two actions the
   trust policy of an `AWSReservedSSO_*` role permits, so the deny did not restrict a perimeter — it made
   every permission-set role in every member account unreachable, from the CLI and the access portal
   alike. The battery contained six probes written for exactly this (`rcp floor: credentials still
   vend in …`), and not one of them could run: `ensure_session` tested credentials with a bare exit-code
   check and aborted the run as a *dead SSO session*, which is the hardening added after two mid-battery
   token expiries. The earlier lesson's fix produced this lesson's blindness, and it did so silently,
   because at the exit code an expired token and a denied sign-in are the same event. The discriminator,
   to apply while writing a verification rather than after: what does the harness itself need in order
   to report at all — credentials, a network path, a role — and can the change under test reach it? If it
   can, the verification cannot live inside that path. Here the outside instruments were the two that do
   not depend on it: Management, which RCPs do not affect by construction, and reading the trust
   policy of the role. A second trap sits behind the first and makes a bad attach look
   fine: a vended role credential lives four hours in `~/.aws/cli/cache`, so nothing fails at attach
   time — the probes run against a session minted before the policy existed and pass. Anything touching
   the sign-in path has to be tested against a *fresh* vend, which means invalidating that cache first.
   Against Lesson 22, its neighbour and not its twin: there the harness cannot *produce* the
   principal a control names, and the silence is a row that was never written; here the harness cannot
   *survive* the control, and the silence is an abort that confidently names the wrong cause — the worse
   of the two, because it comes with an explanation. The script now reads the error wording, stops only
   on an expiry, and records anything else as a floor breach with every probe behind it marked untested;
   the general form applies to any test rig that signs in through the system it is testing.

   **The wording fork above is necessary and not sufficient; the missing half is where to look, not how
   to read.** The fix this lesson produced classifies by error text: expiry stops the run, anything else
   is recorded as a floor breach. On 2026-08-20 `aws sso login` reported success and every `awsds-*`
   profile failed with `ForbiddenException … GetRoleCredentials … No access` — the exact wording of
   2026-08-14, and this time nothing was wrong with the organization: the browser had silently
   re-approved a live portal session belonging to a *different* human, and the token cache is keyed by
   **sso-session name, never by user**, so the wrong identity's token had come to occupy the right
   identity's slot. One wording, two causes, and they demand opposite handling — record the most serious
   finding the harness can produce, or stop and record nothing. A second text rule would repeat this
   lesson in reverse: any pattern narrow enough to recognise the operator's mistake also matches the
   real breach, because the two produce the same sentence *by construction* — the ceiling denies the
   sign-in flow, and a sign-in flow with no assignment behind it is refused by the same call for the same
   reason shape. So the discriminator cannot be a better reading of the answer; it has to be a different
   question, put to a system whose path does not traverse the mechanism under measurement. Here that is
   Identity Center's own listing of what the token is assigned (`sso:ListAccountRoles` against the cached
   token): it never reaches STS, so no SCP and no RCP can shape it. Assigned but refused is the ceiling
   and the finding stands; not assigned is an operator's click and nothing about the estate. The third
   state is what makes it safe to use: "could not tell" must keep the finding, because a hidden breach
   costs an incident and a spurious one costs an investigation. The parent lesson's instruments were
   chosen the same way, for being *outside* the path (Management, which RCPs cannot reach; the role's
   trust policy, which is a read of configuration rather than an exercise of it). The rule generalises
   past sign-in: **whenever a negative result has more than one origin, the separating evidence must come
   from a channel the tested mechanism cannot influence.** A corollary: an
   operator-side mistake can present as an estate-wide finding, so before a harness writes down a breach
   in *every* account at once, ask what single local thing could produce that same uniformity.

   A second instance the same day did not fit the sentence above. Pass 4e denied
   `athena:StartQueryExecution` and probed it. The refusal has exactly one origin — the SCP — so
   "more than one origin" does not describe it; what it has is no attribution in its own text: Athena
   answers with a bare *"You are not authorized to perform: … on the resource"*, naming no policy and no
   id. The battery's `classify()` has read wording since Stage 1c and files a policy-less `AccessDenied`
   as `DENY-NOT-SCP`, *"an IAM/permission-set deny, not the ceiling"* — sound reasoning, wrong here, and
   unfixable by any pattern, because the service never emits the string the pattern would need. Every
   probe written before this one happened to hit a service that names the document, so the assumption was
   invisible for eleven weeks. The remedy was the same one, reached faster for having been written down:
   attribution by a **contrast probe** — the same call, same principal type, same region, one session,
   from an account in an OU the amendment does not reach; it passed authorization, so the two refusals
   can only be the ceiling. The rule is about locus, not ambiguity: *when a result cannot be
   attributed from its own text — because the text is ambiguous or because it is silent — the attribution
   must come from a channel the tested mechanism cannot influence.* Two consequences worth acting on. A
   probe's expected wording is an assumption about the service, not about the control, worth stating
   when writing the probe, because it is the kind that holds for years and then does not. And do not
   fix this by loosening the classifier: teaching it to read a policy-less deny as the ceiling would
   misread every genuine IAM deny in the battery, so those two rows are left reporting `note` rather than
   `ok`, permanently and on purpose, with the contrast probe beside them carrying the meaning.

   A third occurrence — Stage 6's trust defect, 2026-08-22 — extends the progression one step: ambiguous
   text → silent text → absent event. Both SMUS service-role trusts pinned the member account where the
   documented guard wants the domain account, so the service could never assume them — and the observation
   channel itself was empty: a cross-account service `AssumeRole` denial leaves no CloudTrail event in
   the target account. There was no wording to read, no exit code to misread, nothing. The outside
   channel that carried the attribution was the documentation — the published trust contract for
   `AmazonSageMakerProvisioning-<domainAccountId>` names `aws:SourceAccount = the domain account` — read
   against the deployed trust, Lesson 22's remedy arriving through Lesson 24's rule. When the failing
   principal is another account's service, plan the attribution as a reading from the start, because the
   trail on your side will structurally never carry the denial.

   The same shape without a harness in it, and the instrument was a log (2026-08-23). Stage 6
   step 4.3's session found the SMUS notebook unable to resolve `files.pythonhosted.org` while
   `pythonhosted.org` answered. The Resolver query log was read for attribution and reported, for every
   failing name, `BLOCK` against the queried name with the catch-all list id — which reads, exactly
   and only, as *"that name is not on the allow-list"*. It was not: the name was on the list, and what
   the catch-all had matched was a CNAME target one hop further down, a name the log never prints. The
   log also populates no `firewall_rule_action` on an ALLOW, so the allowed names looked un-evaluated
   too — two ambiguities in one field, pointing the same wrong way. A correct hypothesis was abandoned
   on the strength of that reading, which is this lesson's cost measured on its own terms. The
   discriminator was again not a better reading but a different question: a paired probe under an
   identical rule shape, run from a second host in the same VPC — `blobs.duckdb.org` (A records) against
   `index.crates.io` (CNAME to a CDN), both under a wildcard of the same depth. Same rule, opposite
   outcomes, one variable. The general form for any log: a field naming the object you asked about is
   not evidence about the object that matched, and when a system resolves through a chain, indirection,
   or redirect, the log will name the entry point every time.

25. **A borrowed session outlives the command that needed it, and every later error then describes the
   wrong account.** Stage 1d step 9 had to write past `CTS3PV8`, which exempts `AWSControlTowerExecution`
   alone, so the credentials were assumed from Management and exported into the shell. The write was not
   made in that sitting. In the next one, three commands ran as that role without anybody choosing it:
   `list-accounts` was denied — correctly, since it is a management-account API and the caller was now in
   Log Archive — and because the `&&` chain stopped there, the account variable stayed empty and the
   following command built `arn:aws:iam:::role/AWSControlTowerExecution`, producing a second
   `AccessDenied` about the role failing to assume *itself*. Two authorization errors, neither of them
   an authorization problem, and both naming an account the operator had not selected. The general form
   has two halves and they compound. First: an exported credential is ambient state with no visible
   marker — the prompt, the console tab and the CLI profile all still say what they said before, so the
   only instrument is `get-caller-identity`, and `unset` of the three variables is the *pair* of assuming
   them, not an optional tidy-up. Second: a `&&` chain that carries an empty value forward converts a
   missing input into an authorization failure, which is strictly worse than crashing, because the error
   text is plausible and sends the reader to the policy instead of to the variable. Resolution steps abort
   on empty; borrowed sessions are unset in the same block that used them. Against Lesson 24, its
   neighbour: there the harness could not survive the control it measured; here the operator could not
   *see* the identity they were using, and the wrong identity was one they had legitimately created.

   The same blindness has a second entrance: granularity, not duration (2026-08-17, caught by the
   user in review while preparing Stage 4 step 8.3's control-plane pair). Above, a credential
   *outlives* the command that needed it. Here the operator performs the switch and the switch does not
   happen: the AWS CLI caches an SSO token under the `sso-session` name, so profiles sharing a session
   share one identity, however many different people those profiles were written for. Switching
   `AWS_PROFILE` changes the account and the role being *requested* and changes nothing about *who is
   asking*. It does not vend the wrong credential — `sso:GetRoleCredentials` is refused, because the
   token's user holds no such assignment — but it is refused by the portal at vending time, a third
   failure mode dressed as the two the reading was built to tell apart (Lesson 13's shape, arriving
   through the harness rather than through the check). The rule that prevents it is one `sso-session` per
   person, which [`aws/AWS-CLI.md`](../../aws/AWS-CLI.md) already stated and which this drafted config had
   quietly broken by giving four different persona users one shared session. The general form: ambient
   identity is invisible in exactly the places that look authoritative — here the profile name, there the
   shell prompt — so the discriminator is the same in both, `get-caller-identity` and the assumed-role
   ARN it prints, read *before* the call that matters and not after it fails. The corollary for anything
   shared by name: ask what the cache is keyed on, not what the flag you typed is named.

26. **An "already exists" error is the cheapest authorization probe there is — and it proves nothing until
   an unprivileged principal has been shown to get a different one.** Stage 2 step 5.0 had to establish
   that the organization delegation reached its `Resource` list's target entries, and could not: the write
   it had already run, `UpdatePolicy`, authorizes against the *policy* ARN alone, and the stage's only
   other contact with attachments is an import, which calls nothing. The move was to attach a policy that
   was already attached — `DuplicatePolicyAttachmentException` if authorization passed, `AccessDenied` if
   it did not, and no possible mutation either way, because the end state is the state that already held.
   The general form: any create/attach/put with an idempotency conflict can be aimed at an existing object
   and read as an authorization test, which is how a preventive grant gets measured without exercising it
   for real. The half that is easy to skip is what makes it a measurement. The reading holds only if
   IAM authorization runs *before* the service's own conflict check, and that ordering is a property of the
   action, not of AWS (Lesson 21, from the other side) — if it were reversed, a principal with no permission
   at all would receive the same conflict, and the probe would return the same answer on success and failure
   (Lesson 13). So the probe is a pair: the call from the principal under test, and the same call from
   one known to hold nothing. Here the canary returned `AccessDeniedException`, which is what converted the
   two conflicts into evidence. The shape has a boundary: an entry with no existing object to aim at —
   `account/…/*`, since nothing in this design is
   attached to an account — cannot be probed inertly at all, and stays a reading. That is the honest
   outcome, not a reason to create an object so the probe becomes available.

27. **A declarative plan is silent about the values the provider owns — so the setting that has to be
   right *before anything else exists* is precisely the one Terraform will not promise.** Stage 5a step
   5.2 rests entirely on D13: the lake's databases must be born without the `IAM_ALLOWED_PRINCIPALS`
   default grants, because those act at creation time and clearing them afterwards does not reach a
   database that already exists. That obligation is an *emptying*, and
   `aws_lakeformation_data_lake_settings` offers no way to write it. Three forms were tried against the
   pinned provider and none of them states it: omitting both blocks plans as `after_unknown: true`,
   which is Terraform declaring *no intention*; `create_database_default_permissions = []` is refused,
   because they are blocks and not arguments; a `{}` block would declare one entry with computed
   fields, which is not zero. So the security property the stage exists to establish could not be
   expressed at all, and the plan rendered identically in the case where the apply would clear the
   defaults and the case where it would leave them standing. That is Lesson 13's shape moved into the
   plan itself: the artifact you read *before* acting cannot distinguish the two outcomes, which is
   worse than a verification that cannot, because the plan is what authorises the apply.
   The discriminator is one command on a plan you already have, and the obvious route does not work:
   `terraform providers schema -json` marks `computed` on attributes and never on `block_types`, so
   the schema cannot answer it for blocks. The plan can:

   ```bash
   terraform show -json <plan>.tfplan | jq '.resource_changes[] | select(.address=="<addr>") | .change.after_unknown'
   ```

   Anything coming back `true` is decided by the provider, not by your configuration. Ask it on a
   create-or-update plan — on a `no-op` everything is known from state and the answer is `{}`. If the
   cleared state of one of those is load-bearing, the apply must be split so the result can be read
   before anything depends on it, which is why [Recipe D](runbooks/terraform-changes.md) now exists.
   The class is recognisable in advance. The exposed resources are the account-level settings singletons
   — the ones that create nothing and overwrite
   server-side state that AWS, not you, initialised: `aws_lakeformation_data_lake_settings` here, and by
   the same shape `aws_s3_account_public_access_block`, `aws_ebs_encryption_by_default`, and most things
   named `*_default_*`. They have no create, only a put, so whatever you omit either keeps what was
   there before you existed or does not, and only the provider's implementation says which.
   The good outcome is a measurement of one provider version, not a property of Terraform.
   Omission turned out to clear (`DbDefaults: []`, then verified per database: no `IAMAllowedPrincipals`
   grant anywhere). That was obtained by looking, the plan still does not state it, and the next
   provider version can change it in silence with nothing failing — so the read-back is kept rather than
   the split being collapsed. Against Lesson 5, its nearest neighbour: there a property was written
   down and no policy line enforced it; here the property could not be *written down at all*, and the
   tell is a `plan` that renders the same text whether the intention will hold or not, rather than a
   stated intention missing its enforcing line.

28. **When a service keeps its own permission layer above IAM, a principal's reach is the
   *intersection* — and this repository's layout puts the two halves in different slices, so a slice
   is never the unit that answers "what can this persona do".** Stage 5a pass 2 made the governance
   manager's first grants. `identity/sso/policies-approvers.tf` carries a statement called
   `AdministerLakeFormation` (`AddLFTagsToResource`, `GrantPermissions`, `CreateLFTag`), which reads
   like the complete answer to what the persona may do, and on its own grants nothing. Lake
   Formation authorizes separately: the IAM action permits the API call, an LF permission
   (`ASSOCIATE` on the tag) decides whether the call succeeds. The two live in different accounts,
   different slices and different stages, while the natural unit to open is a slice. The failure
   shape is what makes it expensive: before pass 2 that file read exactly as it reads now and the
   persona could not tag a single dataset, and with Lake Formation enforcing, a missing grant makes
   `glue:GetDatabases` return an empty list, not an error. The wrong conclusion is drawn from a file
   that is accurate, and the symptom is an absence (Lesson 13's shape, through a service's own
   result-filtering). The reverse direction has no symptom at all: revoke the LF grant and the IAM
   policy still describes the capability. Lake Formation over IAM is one instance; a KMS key policy,
   an S3 bucket policy, a Glue or RAM resource policy are the same shape. Any claim about what a
   principal can do names both halves or is not a claim. The discriminator: for each capability, can
   you point at the two grants? If you can point at one, the other exists somewhere and you have not
   read it. Against Lesson 20: there several policies deny the same call and only one is proven,
   redundancy making a result ambiguous; here the two grants are each necessary, and reading one
   makes an absence invisible. The mitigation: a comment at each end pointing at the other
   ([`policies-approvers.tf`](../../terraform-live/identity/sso/policies-approvers.tf),
   [`data/README.md`](../../terraform-live/data-governance/data/README.md) §"A permission here is
   the intersection of two systems").

   Amended 2026-08-19 (Stage 5a pass 4c), because the lesson listed "an S3 bucket policy" and still
   did not fire. The intersection has a second trigger, which is not a service: the account
   boundary. Cross-account access requires an allow in the resource policy of the account that owns
   the object and an allow in the identity policy of the account that owns the principal. No second
   permission layer is involved; it is one IAM, whose evaluation rule changes from OR to AND at the
   boundary. S3 has no layer above IAM, so the case does not look like Lake Formation, and
   same-account intuition is wrong here: within one account a bucket policy naming a role is
   sufficient. The drop-box `PutObject` had lived since pass 1 with only its resource half, three
   correct statements naming the persona roles, and the stage file recorded that the missing
   identity half was *"correct rather than missing"*. The failure would have surfaced at the first
   attempt as an `AccessDenied` whose error names the half that is right. The discriminator: before
   claiming any permission works, ask whose account owns the object and whose owns the principal; if
   two accounts, "can you point at both grants?" is the evaluation rule. In review, a resource
   policy that names a foreign principal is by itself always incomplete, in every service, so it
   marks either an identity-side statement somewhere or a dead permission.

   Amended again 2026-08-20 (Stage 5a pass 4d, when the drop-box `PutObject` ran), because "the two
   halves" is the wrong arity on an encrypted write path: there are three. The write succeeded only
   because the identity half (`WriteIngestionDropBox`), the resource half
   (`AllowInteractiveWriterPutOnly`) and the lake CMK's key policy meeting `UseLakeDataKeyViaS3` all
   agreed at once: three policies in two accounts, one call. The third term is present on every
   write to a bucket with SSE-KMS default encryption, because S3 calls `kms:GenerateDataKey` with
   the caller's credentials. The first two halves announce themselves on failure; the key term
   surfaces as a KMS error about an action nobody wrote in the policy they are debugging, the shape
   the Athena `INSERT` failure took the day before (Lesson 34). On success the key term is the only
   visible one: the `PutObject` response echoes `SSEKMSKeyId`, naming the key and its owning
   account, while nothing in the response mentions the bucket policy or the identity policy. The
   third discriminator: is the target encrypted, and with whose key? A key in another account is a
   third grant on the same call. A successful encrypted write is read for its `SSEKMSKeyId` rather
   than its exit code, because that field is a positive proof of a grant that no failure elsewhere
   would have attributed correctly.

   Amended 2026-11-22 (Stage 6h decision 8 (a)), because a database reached over a port adds a fourth
   term, the network. The decision said that under the wide tag `for-use-with-all-datazone-projects=true`
   the schema `GRANT` is the only per-project gate on the notebook and Data API doors, and the
   per-sitting recommendation kept the second project out of `projects` while its 5.2b connected from
   that project's notebook. The tag widens IAM alone: AWS's project policy admits every project role to
   `GetCredentials`, and the workgroup's security group still admits `5439` from the map's projects
   only, so the step would have read a timeout and measured the network instead of the grant (Lesson
   42). Read in the code on 2026-11-20, before any sitting ran it. The Data API reaches the workgroup
   from AWS's side and is the one door where the grant stands alone. The fourth discriminator: for each
   door, name the IAM grant, the database grant and the rule that admits the packet. A switch that
   widens one of them opens no door, and gates keyed off one map widen only where the switch reaches.

29. **An attribute assigned to describe a thing becomes a selector the moment somebody writes a rule
   over it — and the rule inherits every resource that wears the attribute for an unrelated
   reason.** Stage 5a pass 3 was one expression away from sharing the drop-box. The classification
   ontology gives `classification=internal` to the drop-box database for a considered reason:
   arrivals are user-supplied, and the fail-open default says an unclassified arrival is ordinary
   working data rather than invisible. The default consumer share was then written as
   `classification ∈ {public, internal}`, a sensitivity predicate, and sensitivity is not the
   question a share asks. A share asks whether people may read this, and the drop-box's answer is
   no: it is the letterbox whose contract is write, never read back. Two correct decisions, one
   accidental intersection. It was caught at the apply, by reading the expression against the
   catalog as actually tagged rather than against the model. A tag ontology read as prose looks like
   a taxonomy; read as a selector it is a set of `WHERE` clauses, and a value chosen for meaning A
   silently qualifies for rule B. Before writing any grant, SCP condition, ABAC rule or
   bucket-policy tag match, enumerate what currently carries each value and ask whether every one of
   them belongs in the result; only the inventory will tell you. The gate belongs on the axis that
   expresses the intent: the fix was not to re-tag the drop-box but to add the dimension the rule
   was about (`layer`), leaving each attribute saying the one thing it was chosen to say. The rows
   would not in fact have leaked, because the unregistered location blocks the read, and that is the
   argument to distrust (Lesson 5 in reverse): an unintended grant is a defect whether or not a
   later control happens to cover it, because nobody chose the coverage.

30. **A tool's failure is not a property of the world — and if it gets written down as one, the
   record carries the tool's limit forever.** Stage 5a pass 2 could not fetch AWS's Lake Formation
   pages: they are JavaScript-rendered and the plain fetcher returned no body. The handling was
   right in every visible way: the missing information was not asserted from memory, the gap was
   recorded, the question deferred to the stage that could measure it. But the caveat in
   `REFERENCES.md` said the pages "did not return a body to an automated fetch", which reads as
   *these pages cannot be read*, when the true statement was *this fetcher cannot read these pages*.
   One session later a rendering browser opened all of them in a minute, and the deferred question,
   whether the governance-manager persona can grant as well as tag, was answered by a sentence in a
   page nobody had failed to read, only failed to try. Before recording an unknown, name the
   instrument that failed and ask what a different instrument would see. An unread source is a gap
   in the record, not a fact about the source. The same shape sits behind an `aws` call that fails
   on the wrong profile, a plan that "cannot express" something the API supports, and a check that
   returns empty: each says something about the reach of the instrument first, and the world second.

   A second occurrence (2026-08-22) moved the limit inside the API's own contract. `US-8` read
   permission boundaries through `iam list-roles`, and `ListRoles` omits `PermissionsBoundary` by
   documented contract (`GetRole`-only, with `Tags` and `RoleLastUsed`), so the reading was a
   constant `null` for every role that had one. The check reported the estate's first real project
   role as unbounded while `get-role` showed the boundary in place. Reading everything the response
   returned is not enough; the field contract has to be read, because the drop happens at the API's
   end, not in the collection code (Lesson 31's "what did the collection drop?" one layer deeper).
   The defect survived from birth because no object existed that could falsify the check (Lesson
   13's shape stretched over time).

31. **A check inherits the scope of the account it was written in, and keeps reporting `pass` about
   that one while the design spreads past it.** `DL-6` decides whether Lake Formation's
   create-defaults still grant `IAM_ALLOWED_PRINCIPALS`, the reading D13 rests on. It was written at
   Stage 5a pass 1, when Data Governance was the only account with a `DataLakeSettings`, so it read
   `DATA_PROFILE`. By pass 4 two more accounts had one, both in the failing state, and the check was
   green. It answered its question correctly about a population that had stopped being the whole
   population. This is not Lesson 13, whose check cannot tell success from failure; this one
   discriminates perfectly and is pointed at the wrong set, which looks like evidence where Lesson
   13's failure looks empty and invites suspicion. A check's scope is part of its claim, so write
   the scope into the line it prints: `DL-6 (awsds-infra-dev)` can be falsified by counting
   accounts, `DL-6` cannot. The trigger to re-read every check is a topology change, not a code
   change: the day a second account gains a resource that only one had, every instrument that reads
   that resource is scoped until proven otherwise. Pass 3 wrote the debt down; it still shipped one
   session of a green check over two failing accounts, which argues for extending the instrument in
   the same sitting as the resource.

   The same mechanism also arrives as a false `FAIL` (2026-08-21, Stage 6 step 1.3). `US-2` asks
   whether a DataZone domain exists outside Data Governance. It counted the rows `datazone
   list-domains` returned in each account and treated any non-zero as *"a domain was created here"*,
   true in a world where nothing is shared. The account association shares one domain into the
   member accounts, so on the day the association succeeded the check went red in both, about a
   domain that had never moved. Two things generalise. The tell is cheaper than counting accounts:
   the failure arrived from the act that was supposed to work, so a check that goes red at the
   moment a step succeeds is audited before the estate is. And the fix is a discarded field, not
   scope: the collection built `(id, name, version, status)` and threw away the ARN, the one
   attribute carrying the owner. A check that infers a property it could have read (ownership from
   who is asking, instead of from what the API returned) is the shape to look for. Ask of any
   list-shaped check: what did the collection drop, and does the verdict depend on it?

32. **Two spellings of the same object survive indefinitely while nothing has to build it — and the
   side that has to build it is the one that was right.** For weeks the plan said both "scratch +
   derived-zone **buckets**" (`architecture.md`, `conventions.md` §6, the Stage 5a table) and
   "scratch and derived **prefixes**" (D13, `identity/sso/`'s owed-grants note, Stage 1b, the
   permission set's own description). Both entered in the same commit, so it was one object with two
   vocabularies, and neither spelling failed anything because no code had yet had to pick. The
   disagreement surfaced at the authoring, as a cost question: a second bucket needs either a third
   CMK the cost model does not carry or a key shared for no reason. The tie-break: follow the
   citation. All three "bucket" lines credited D19, which never mentions `scratch`; the origin is
   D13, *"non-registered prefixes (scratch, artifacts, model outputs) keep ordinary IAM access"*,
   where `scratch` names a class of thing beside `artifacts` and `model outputs`, not a resource.
   When two files disagree about what something is, the one closer to the mechanism wins: the IAM
   side had to name a resource in a policy, the topology side only had to draw a box. The cheap
   check is the citation itself: a claim that cites a decision which does not contain it is the
   copy, not the original.

33. **One intent enforced in two places diverges — and sharing the *values* while duplicating the
   *structure* is what makes it look like it cannot.** "Reachable only over the VPN" is written
   twice in this estate: `DenyOutsideTrustedNetworks` in the lake's bucket policy, and
   `DenyControlPlaneOffVpn` in the six persona permission sets. The resource half carries three
   branches (`aws:SourceVpce`, `aws:SourceIp`, `aws:PrincipalAccount`), because traffic can arrive
   by more than one path; the identity half carries one, `aws:SourceIp`. Stage 5a pass 4d measured
   the difference: tunnel traffic to S3 leaves through the `[P]` gateway endpoint carrying the
   WireGuard host's private address (`10.20.160.254`) and an endpoint id, while Glue and Athena
   leave by the internet gateway wearing the Elastic IP, so the identity half denies every direct S3
   call a persona makes from inside the perimeter, including fetching the person's own query result.
   The resource half was written against the measured topology; the identity half against the
   intended one. The trap is partial de-duplication: both halves read the Elastic IP from the same
   `[P]` state and neither pastes it, so the design looks like it has one source of truth. It has
   one source for the values and two hand-written copies of the branch structure, and the structure
   is where they disagree. Nothing compares them: `terraform plan` sees two unrelated documents, and
   each half is plausible on reading. When one sentence is enforced at two layers, ask whether the
   shape is derived or retyped; a shared variable inside two hand-written conditions is the most
   convincing disguise for a divergence. It survived because a deny is only debugged by the traffic
   it wrongly blocks: the bucket policy sits on the hot path, so an over-broad branch there breaks a
   legitimate read on day one; the identity deny fires only when someone is off-VPN, a case nobody
   exercises deliberately, so no apply, review or plan could surface it, and only a behavioural
   proof from a real session did. A control that is correct in the common case and wrong in the rare
   one reports healthy for as long as nobody tries the rare one. Two smaller shapes fell out of the
   finding. A guard can foresee the right symptom for the wrong cause: `permission-sets.tf` carried
   a `precondition` whose message predicts "deny every call from every network for all six
   personas", written against the address list arriving malformed, and nothing in it considers a
   well-formed list whose key is irrelevant on the path the traffic takes. And the proposed fix was
   aimed at the wrong list, the consumers' endpoints rather than the VPN home's, because
   `consumer_vpce_ids` is built along "who consumes the lake" and was being asked "what is on the
   network path"; the two intersect today by coincidence, since the single VPN home is also a
   consumer (Lessons 10 and 29 together).
   Closed 2026-08-20: the fix is applied and proven, and the proof shape is the reusable part. The
   third condition (`StringNotEqualsIfExists aws:SourceVpce` over the VPN home's gateway endpoints)
   went in, and the evidence was taken three ways. (a) The same call before and after: `s3api
   list-buckets`, the call whose CloudTrail record diagnosed the defect, moved from *explicit deny
   in an identity-based policy* to the implicit deny, one variable changed. (b) A contrast pair: one
   action (`GetBucketLocation`), two buckets, one session; the granted bucket succeeds, the lake
   bucket implicit-denies, which separates *"the network is blocked"* from *"this bucket is not
   granted"*, two hypotheses that had produced identical output under the over-broad deny. (c) Both
   provisioned roles, not the document: the defect belonged to a shared fragment, so the fix is
   proven only where the fragment lands, in the two accounts that failed identically. A deny
   debugged only by the traffic it wrongly blocks is also closed only that way; the apply proves the
   document changed and nothing more, so the fix and its behavioural proof belong in the same
   sitting. And while an unrelated explicit deny is in the path, every implicit deny behind it is
   unmeasurable, so a fix like this one restores the evidentiary value of every negative control
   downstream (here, D13's whole mechanism).

34. **A deferred obligation recorded only at the deferring end is a promise the receiving stage
   never gets — and a decision scheduled around an unexercised capability inherits a premise nobody
   measured.** The lake's registration role shipped read-only at Stage 5a pass 1, its comment
   deferring the write half to "Stage 9, which amends this policy (its step 2)", and Stage 9's file
   never carried that amendment. Meanwhile Stage 5a's own file scheduled a one-way-door decision,
   *load sample rows through Athena before 4.3's amendment closes that door*, on the belief that the
   in-account write path was open. Three files, three spellings of one capability: the plan said
   *open*, the code said *deferred*, the receiving stage said nothing, and all survived because
   nothing had exercised the path. This is Lesson 20's mirror: an unexercised allow-path is as
   unmeasured as an unexercised deny, and it fails the first time someone needs it rather than the
   first time someone attacks it. The first governed write attempted (2026-08-19) measured all three
   files at once: denied, the vended session naming `kms:GenerateDataKey`, and the mechanism side
   was the true one again (Lesson 32). The user's against-recommendation choice to load rows
   surfaced it in the cheapest configuration, one account, one role, one key, instead of inside
   Stage 9's cross-account job, where the share, the job role and two keys would all have been
   suspects. Two discriminators. When a comment defers work to a later stage, open that stage's file
   and write the obligation there in the same sitting (Lesson 4's state-in-one-place, for plans; the
   check is Lesson 32's citation test in reverse, follow the promise to its addressee). And before
   scheduling anything "before the door closes", try the door: both options of the sample-row
   decision described a door that was not there.
   Stage 19's decision 20 counted on *"two data products, told apart by the owning project alone"* in
   one domain, while `CreateDataProduct`'s prerequisites, read for the stage on 2026-10-28, state a data
   product's name unique within the domain; release F's second import measured it on 2026-11-16, a
   conflict the CLI counts as an update (`SUP-369`, decision 26). A decision that relies on a platform
   behaviour reads the API reference's prerequisites for it before it is taken.
   Stage 6d's decision 17 (a), offered on 2026-11-17, measured a notebook run in Sandbox *under a control
   that pins `VPC_ONLY`*; on 2026-11-18 DataZone's service reference gave `StartNotebookRun` no resource
   type and no condition key, so the promised control had no key to write, and its fallback, the domain's
   VPC, shows binding only through a negative that needs a quota the decision kept at 0. An option that
   promises a policy control names the condition key it writes, read from the service reference, before
   the card is offered.
   Stage 6e's decision 13, taken on 2026-09-12, left the `bedrock` endpoint's policy unscoped on the premise
   that SageMaker Unified Studio's blueprints call Bedrock's control plane through it, and wrote the premise
   down as unexercised. Once Stage 17 had used the features, ten weeks of trail read on 2026-11-22 showed
   none of their calls through the endpoint (`SUP-426`), and the user kept the decision on another ground,
   the layer an endpoint policy binds. A decision that names its premise as unexercised can be re-read
   against it; this one was, three times.

35. **Adopting an object into infrastructure-as-code silently invalidates every *procedure* written
   about it — and the adoption touches none of the files that carry those procedures.** Stage 2 step
   5.5 imported the ten Organizations policy documents into Terraform. Nothing about that commit
   reached `POLICIES.md` or the battery runbook, because adoption changes code and state, not prose
   about the object, so both files went on saying that an amendment is `update-policy` in place.
   Four days before pass 4e, that instruction was copied out of them into a stage file as the plan
   for the next act, wrong by a whole stage. Against Lesson 11: there a change of authorship
   invalidates claims, and the remedy is to re-read the decisions whose enforcement depends on it;
   here it invalidates instructions, and the remedy is to grep every prose file for a mutating
   command naming the object and correct it in the adoption's own sitting. A procedure has no
   revision trigger and no gate; `check-index.py` reads the documents' `Sid`s and would not have
   noticed, and neither would a plan.

   The failure shape earns the number. A stale procedure that errors is self-correcting; this one
   succeeds: `update-policy` would have returned cleanly, the document would have attached, every
   gate would have stayed green. The damage was one layer down: the tracked JSONs carry
   `<PLACEHOLDER>` tokens substituted at render time, and `awsds-org-scp-ou-data.json` carries
   `<ACCOUNT_ID_DATA>` inside the D27 crawler carve-out, so the hand-uploaded document would have
   held an `ArnNotEquals` comparing against the literal string `<ACCOUNT_ID_DATA>`: a carve-out
   matching no principal, no error at upload or evaluation, a control turned decoration (Lesson 5,
   by accident). Two guards exist against exactly that, `render.py`'s survivor check and
   `policies.tf`'s precondition, and the abandoned path uses neither: the guards were built into the
   sanctioned route, so leaving the route leaves the guards, and nothing announces it. While reading
   any procedure, ask whether it names a command that mutates a real object, and whether that object
   is still changed the way the text says; if the text predates the tree that now owns the object,
   assume it is stale until checked.

36. **"Auto-enable" is a word each service defines for itself — and a cross-service finding written
    down in the stage that hit it stays in that stage.** Found 2026-08-20, checking Stage 5a step 13
    against the service before running it: the third time this plan made the same assumption about a
    different service, and the second time it had already been corrected in writing.

    Three security services share a management shape: delegate administration to Audit, then turn
    the thing on for the whole organization. The semantics underneath are not shared, and this
    project has measured three answers:

    | Service | What "auto-enable" actually covers | Where it was learned |
    |---|---|---|
    | GuardDuty | `ALL` — existing accounts included | Stage 4, recorded; Stage 15 step 2 inherits it |
    | Macie | **new accounts only**; existing ones added one at a time by the administrator | Stage 11, corrected 2026-08-17 |
    | Security Hub CSPM | **new accounts only, current Region only** — so on an organization whose accounts all already exist, it covers **none of them** | Stage 5a step 13, corrected 2026-08-20 |

    The plan wrote *"auto-enable for existing and future accounts"* into Stage 5a because the shape
    was familiar from GuardDuty; nothing about the sentence looked like a guess, because the
    sentence next door had been true.

    The repair was not a different setting. For Macie the fix was "then add the existing accounts
    too": same feature, more work. For Security Hub the fix is a different feature, central
    configuration, with its own prerequisite (a home Region / finding aggregator), its own API
    family, its own console workflow, its own drift semantics, and an account-level API surface that
    is refused for accounts a policy governs. When a mechanism assumption turns out wrong, budget
    for the possibility that the thing the plan described does not exist, and that its replacement
    changes who runs the act, from where, and what else must be true first.

    The second half is about this repository. The Macie instance was found, understood and written
    down, dated, in Stage 11's Status row, because that is where it was discovered. Stage 5a's step
    13 then carried the same wrong assumption for three more days, because nothing routes a reader
    from "I am executing Stage 5a" to a paragraph in a sibling stage: `CLAUDE.md`'s routing table
    sends you to the stage you are executing and to the decisions it consumes. A finding about the
    stage's own subject belongs in the stage. A finding about a class of thing (a service family, a
    provider behaviour, a console pattern) belongs somewhere cross-cutting, here or in
    `docs/AWS_STATE.md`'s expectations, and in the stage; the waste is the third stage rediscovering
    it. While writing any correction down, ask whether the sentence would be useful to someone
    configuring a different service. If yes, the stage file is the wrong only-home for it.
37. **A sentence written in the perfect tense from an intention is, from that moment on,
    indistinguishable from a record — and all three of this project's have been authored in the
    commit that was about to make the reading available.** Promoted to a lesson on the third
    occurrence (2026-08-21), by the rule the second one declared: two instances are a pattern, a
    third in a different shape is a lesson.

    | # | The sentence | Written | Falsified | By what |
    |---|---|---|---|---|
    | 1 | a `CLAUDE.md` bullet describing the VPN host's state | Stage 4 | same day | reading the host |
    | 2 | *"step 0 is now runnable"*, Stage 6's Status row, commit `5df5a83` | 2026-08-21 | hours later | running step 0 |
    | 3 | *"**Pulled forward and applied before this stage:** `production/registry/` … and `production/pki/`"* | 2026-08-16 | five days and two full stage reviews later | auditing the prerequisite before executing it |

    All three were written by the same hand, in the same motion, and none was a lie: each was a true
    statement of what was about to be done, typed into a document, and then the doing either did not
    happen or came back with a different answer. The commit that carries the sentence is
    systematically the commit before the evidence exists: the ordinary sequence of writing the plan
    and then executing it.

    The third is the expensive one. A prerequisite in another account, owned by a stage that had not
    started, asserted once in one Prerequisites row. Nothing could catch it: `check-plan-refs.py`
    validates identifiers, links and sizes; `slices.py` validates the declared slice table against
    the tree and would not look for a folder nobody declared; `./aws/studio.py` never asks;
    `./aws/supplychain.py` reads ECR and the CA but gates its note→fail flip on a host two stages
    away, so it reports green over the absence. A false claim about state degrades gracefully:
    reading it produces no error, only the belief that something was done. Its only symptom was that
    the other files disagreed: the owning stage said "runs before Stage 6" in the future tense, a
    `.tf` comment scheduled the slice at Stage 7, and the decision's navigation row never listed
    Stage 6. Four statements, three tenses, no gate between them.

    The tell is cheap. This repository dates and grades its claims (*SATISFIED 2026-08-19*, *4d AND
    4e are DELIVERED (2026-08-20)*, *measured*, *0 FAILED*), so the question to ask of any
    perfect-tense clause is not "is this true?", which invites a re-derivation, but why this clause
    carries no date, no measurement and no delivery verdict when the clauses beside it in the same
    row carry all three. In case 3 that asymmetry was visible from the day it was written.

    Two practices, both nearly free:

    - Write intentions in the future tense and let the past tense be earned by a reading. *"runs
      before Stage 6"* and *"applied 2026-08-16, measured"* are both fine; *"applied before this
      stage"* with no date cannot be told apart from either.
    - Where prose cannot be checked, move the obligation into a structure that can. The repair here
      was a row in the pass table, a row in the build table, a sentence in the ordering paragraph,
      and a `layers.py` rank: four places an executor reads, against one row nobody executes from.
      Prose is where an intention and a reading part company, so stop asking prose to carry a
      dependency.

    The scope test: the risk is concentrated in claims about work outside the file's own stage or
    account, because those are the claims no gate reads and no owner re-reads. A stage saying what
    it itself did is checked by the next person executing it; a stage saying what another stage
    already did is checked by nobody.

38. **An identifier read out of prose is a claim, not a reading — and it travels further than the
   sentence that carried it.** Stage 6 step 1.3's table named the RAM permission the account
   association would attach: `AWSRAMPermissionDataZoneDefault`, *"never
   `AWSRAMPermissionDataZonePortalReadWrite`"*. Both names came from a documentation page's body
   text, read carefully and quoted accurately. Neither exists. `ram list-permissions --resource-type
   datazone:Domain` publishes six permissions and no name resembling either; what the console
   attaches is `AWSRAMPermissionsAmazonDatazoneDomainExtendedServiceAccess`. The decision the
   sentence expressed, no data-portal access, was right, available, and taken; only the proper nouns
   were fiction. The damage is where the wrong name ends up: by the time this was measured,
   `AWSRAMPermissionDataZoneDefault` had reached `docs/SMUS.md` twice and a comment in
   `terraform-modules/sagemaker-prereqs/blueprints.tf`, where it was the stated reason the blueprint
   resources live in the member account's slice. A name is the most portable thing in a document: it
   gets quoted without its hedge, survives every re-read because it looks like a fact, and ends up
   load-bearing in a file nobody re-checks against an API. This is not Lesson 16 (a wizard
   under-specified, fields the documentation does not name): here the documentation named something
   confidently and the API disagrees. Nor Lesson 23 (bind to contents rather than a name, about
   drift over time): this name never had a referent. The discriminator costs one command: every
   class of identifier this project quotes has an enumeration behind it (`ram list-permissions`,
   `aws iam list-policies --scope AWS`, a service's `list_*.html` action table, a registry's tag
   list). If a plan sentence names an AWS-published identifier, enumerate the namespace before the
   sentence is written; if the name cannot be enumerated yet, say *"the console's no-portal option,
   name unread"* rather than inventing the precision. The tell in review: a proper noun with no
   measurement date beside it, in a file whose neighbours all carry one (Lesson 37's shape, for
   nouns).

   Amended 2026-08-23: the more dangerous variant is a mechanism read out of prose and written down
   as a measurement. While extending the DNS Firewall allow-list on 2026-08-22, the question *does
   `*.name` reach a nested subdomain* was settled from a documentation summary and then recorded, in
   a module comment, a stage step, `REFERENCES.md` and a log entry, with the words *"measured rather
   than assumed"*. The claim happened to be true, which made it costly: it read as a closed
   question, so the next reader had no reason to ask what else governs a match, and the thing that
   governed it (the whole resolution chain is evaluated, so a listed name whose CNAME target is
   unlisted is blocked) went unexamined for a day while the fix it produced did not work. An
   identifier read out of prose stays a name; a rule read out of prose becomes the recorded
   explanation for behaviour nobody has watched. The tell is the word: "measured" is reserved for
   something this project ran, and a doc reading that says so is worse than an admitted guess,
   because a guess invites the measurement and a false measurement forbids it.

   Read again 2026-11-17: the plan named release T's backup of 2026-11-15 22:38 UTC as GitLab's newest,
   from the sittings' records, while the host's 03:00 UTC timer had taken one during release F's sitting,
   at 03:01 UTC on 2026-11-16; the deadline it sets moved from 2026-12-16 to 2026-12-17 once the bucket was
   listed. A timer acts in every sitting the host is up for and in no sitting's record, so the newest
   object is read from its store.

39. **What a console wizard fills and the authoring API does not require is still required — and the
   validator is the deploy and the teardown, so an incomplete object pins its dependents in both
   directions.** Stage 6's blueprint configurations were created through
   `PutEnvironmentBlueprintConfiguration`, which accepted objects missing three things the
   Enable-Tooling wizard always fills: the manage-access role, the projects-bucket `S3Location`, the
   `KmsKeyArn`. Nothing failed at Put time. Each absence surfaced only when a project tried to
   deploy an environment, and when a stuck project tried to delete one: teardown validates the same
   fields, so a project born under an incomplete configuration could neither finish nor be removed
   until the configuration was completed. Five portal attempts paid for the ladder one rung at a
   time (2026-08-22). This is Lesson 16 inverted: there a human at a wizard answers fields the plan
   never named; here no wizard was used, the API was the lax surface and the wizard was the de facto
   completeness specification. When automating an act a console wizard also performs, enumerate the
   wizard's fields and treat every one as required, whatever the API's schema says. The second face,
   from the same sitting: the strict validator arrives one act late. `CreateProjectProfile`
   validated nothing against the blueprint templates (a locked `lifecycleManagement = "true"` sailed
   through where the template's enum is `ENABLED`/`DISABLED`) and the error arrived from
   CloudFormation at the first deploy; then `UpdateProjectProfile` validated what Create had not
   (required template parameters with no default). An authoring API that accepts an object proves
   only that it parses; the act that has to build or redeclare it is the real validator (Lesson 32
   as a lifecycle rule), and the templates were downloadable all along (Lesson 38: check locked
   values against the template, never against prose). Validation deferred past the authoring act
   lands on a destructive or irreversible act, so the defect is discovered where it is most
   expensive to hold: a system that cannot deploy and cannot tear down.

40. **The door a call takes is a fact of resolution and routing — the service's endpoint roster
   predicts nothing, and an endpoint's private zone answers for its whole subtree.** One sitting
   measured three doors and a no-door, from one laptop on the tunnel (2026-08-23/24). `sts` left
   through the interface endpoint: private DNS had hijacked its name, so a deny keyed on gateway
   endpoint ids denied a call that was on the VPN. `s3control` left through the S3 gateway: it has
   no interface endpoint here, which a derivation turned into "so it rides the IGW", and CloudTrail
   refuted; a gateway route matches a prefix list, `s3-control.<region>` resolves inside `pl-s3`'s
   ranges, and "has no interface endpoint" says nothing about the IGW.
   `agent.datazone.<region>.api.aws` left through nothing: the `datazone` endpoint's private hosted
   zone is authoritative for the entire subtree of the name it serves, holds only the apex, and
   answers NXDOMAIN for every subdomain that exists only in public DNS, with no fallback, for every
   client of the VPC resolver, the full-tunnel laptop included. The roster is a list of what AWS
   sells; resolution is what this VPC does, and only the second is a fact here. Both are measurable
   for a cent: `dig` from inside, `vpcEndpointId` in CloudTrail. The subtree half is the sharp edge:
   `PrivateDnsEnabled` reads as "this name now resolves privately" and means "this subtree now
   resolves only here"; the blast radius is every name under the service name, including ones the
   vendor's own front-ends need (the SMUS portal's `agent.datazone…`, documented
   public-internet-required, went NXDOMAIN and broke the portal on the VPN). No allow-list sees it:
   the DNS Firewall filters queries, and these queries were answered, authoritatively, with nothing.
   Distinct from Lesson 3, which is about policy conditions anchored on `[E]` endpoint ids; this is
   the path itself mispredicted from the roster. The design-B corollary: a design that multiplies
   interface endpoints multiplies authoritative private zones, each shadowing a subtree, a cost no
   endpoint price list carries.

41. **A vendor "required" travels without its premise — and the page that says required can carry,
   lower down, the table that contradicts it for your design.** `datazone` entered both Interactive
   endpoint lists on one comment: *"the SMUS network-isolation page marks it REQUIRED under VpcOnly,
   so an app cannot reach the domain without it."* Three errors in one sentence, all checkable from
   the page (2026-08-24). The premise is swapped: the page never says `VpcOnly`; its required table
   is scoped by the page's own isolation definition, *"access to the public internet is denied from
   the Amazon VPC"*, which is design B. The consequence is refuted by the page (*"network calls …
   route over the public internet when that network path is available"*; design A has that path,
   with `datazone.<region>.api.aws` allow-listed), by this estate's history (six of the fifteen
   "required" endpoints have never existed here and the create path closed end to end), and by the
   page's own troubleshooting table (*"Private with NAT + Private with NAT: Works as expected. No
   action needed"*). The same page carries a third table two prior readings never recorded, *Public
   internet access*: the portal's client assets, its client APIs (`agent.datazone.<region>.api.aws`
   among them) and the IdC sign-in endpoints require the public internet, so one page instructs the
   endpoint and requires a name that endpoint's private zone shadows. Where the tables collide, the
   browser-facing one wins: a portal is a web client, and no interface endpoint serves a web
   client's edge. "Required" is always required-under-a-premise, and the premise is what falls off
   in transit (Lesson 38's failure for names, applied to a requirement's scope). The comment even
   declared itself, *"the ONLY entry added from that page on faith"*, and the self-award of an
   exception is not a discharge: an entry marked "on faith" is a scheduled defect, and of the whole
   list it was the one that broke. When copying a "required" row, copy the sentence that scopes the
   table, and read the whole page; the contradicting table sat three scrolls down a URL this
   repository had already cited twice.
   Second instance, 2026-09-05 (the 6b-6d review), and it nearly bought a NAT gateway. The MWAA
   Serverless networking page states that a workflow's subnets *"must have a route table to a NAT
   device (gateway or instance)"*; read alone, that makes orchestration D38's first named exception
   and puts a ~USD 36.50/month standing line into a USD 50 estate. The premise is the section
   heading: that list scopes *"Public routing over the internet"*, and the next section, *"Private
   routing without internet access"*, requires the opposite, *"must not have a route table to a NAT
   device … nor an internet gateway"*, with three interface endpoints and a self-referencing
   security group instead. When a vendor page offers two topologies, the requirements list you hit
   first belongs to whichever one it is under; the tell is a "required" whose premise names a
   network shape nobody checked against ours.
   Third instance, 2026-11-16 (Stage 19 step 9), with the premise in this repository's own register.
   Act 7 granted the load's database role to `IAMR:<the project role's name>`, *"Stage 9 9.3's
   shape"*; `AWS_STATE.md`'s row for that shape reads *"the name assumes a session with no
   `RedshiftDbUser` tag"*, and a SageMaker project role carries one, `user-project@<project id>`,
   written by DataZone. The job connected as `IAMR:user-project@<project id>`, auto-created and
   holding nothing, and failed *"permission denied for schema trades"*, while the granted user waited
   for a session no door opens. A recipe copied to another principal carries the conditions of the one
   it was measured on: read the target role's tags before naming its database user (`SUP-205`).

42. **A permission failure is a response; a network failure is the absence of one — and CloudTrail
   separates "denied" from "never arrived".** The on-VPN portal break arrived with a plausible
   cause: the same week had re-keyed `DenyControlPlaneOffVpn`, so the deny was the suspect. The
   symptom had already ruled it out. An IAM deny is an answer (HTTP 403 with a body, a console
   naming the policy family, a CloudTrail event carrying `errorCode`), because the request reached
   the service and was evaluated. The browser's *"Failed to fetch"* is the opposite shape: `fetch()`
   rejecting before any HTTP exists (DNS, TCP, TLS, CORS), which no policy can produce. The
   discriminator costs one query: CloudTrail held 45 events from the home address and zero from the
   tunnel, same portal, same minutes. Zero events is not a deny; a deny leaves an event. The
   suspected policy was never evaluated, because nothing arrived. Classify the failure by what came
   back (a body, a refusal, or silence) before opening any policy document, and let CloudTrail's
   presence or absence split the last two. The suspect also failed the sign test: the re-keying was
   permissive for the suspected path. This is Lesson 24's channel discipline pointed at a different
   pair: not benign-vs-serious wordings of one denial, but denial-vs-no-arrival, which no wording
   can distinguish because one of the two has no words.

43. **A browser is a term in the reach question, and its policy is one no AWS instrument can read —
   so every gate in the estate stays green through a total outage.** Removing the `datazone`
   endpoint discharged the NXDOMAIN shadowing of 2026-08-24, and the portal on the tunnel then
   failed with the identical words, `TypeError: Failed to fetch`, on the catalog tab and on the
   JupyterLab space. The surviving endpoints' private zones were answering correctly (the whole
   `*.studio.<region>.sagemaker.aws` subtree, `glue`, `lakeformation`, `athena`, all to
   `10.20.x.x`), the design working as intended. But the portal is a public origin, and a browser
   gates a public page's request to a private address behind a permission (Chrome's **Local Network
   Access**); ungranted, `fetch()` rejects before any HTTP exists. `curl` from the same laptop, the
   same minute, reached every one of those addresses; it implements no such policy. Everything this
   repository owns read clean throughout: `DN-1` 43/43, the DNS Firewall allowing, CloudTrail
   silent, `dig` answering, `terraform plan` empty. The only instrument that could see it was a
   person clicking a permission. CloudTrail could still attribute it afterwards, and that is the
   reusable move: the calls that succeeded after the grant name what was failing before it. The
   catalog tab resolved to Glue at the `glue` endpoint, the JupyterLab launch to the SageMaker API
   at `sagemaker.api`, both arriving from the VPN host's private address, while the ~25 minutes of
   the outage held zero arrivals. The trail cannot see a browser-side refusal, but the shape of the
   recovery identifies it: read the first successful minute to learn what the silent minutes were
   trying to do. Lesson 28 said reach is an intersection; the intersection does not stop at AWS.
   When a control plane's client is a browser, its terms join the product (origin classification,
   CORS, private-network gating, mixed content, cookie partitioning), and they share a shape: they
   are properties of the requesting document's context, so they are invisible to the account,
   invariant under IAM, and untestable by any harness that speaks HTTP without being a browser. Two
   structural corollaries. A full-tunnel client resolving through a VPC that holds interface
   endpoints has been moved into those endpoints' address space without anyone deciding to: every
   public web console for those services inherits the gate, as a side effect of a DNS setting made
   for the compute plane. And the fixable case was the exception: `datazone` could be deleted,
   `sagemaker.studio` cannot, so the class is in general repairable only by moving the client off
   the resolver (open question 23). A per-origin browser grant is the interim, and it is not
   infrastructure: no gate asserts it, no state file holds it, and it dies with a browser profile.

44. **What peering shares is an address, never a path — and a topology drawn as boxes and lines
    hides exactly that.** (2026-09-05, while the single-egress hub was being designed.) The request
    was ordinary and, drawn on a whiteboard, correct: one internet gateway in a hub VPC, one NAT
    gateway behind it, every other VPC reaching the internet through it. AWS forbids all three legs
    of that sentence: a peered VPC cannot use its neighbour's internet gateway, NAT device or
    gateway endpoint, peering is not transitive, and a peering route may carry only the peer's CIDR,
    so the drawing describes a path that silently blackholes rather than erroring. A connectivity
    primitive advertises what it joins, not what it forwards, and every "shared" gateway behind it
    is an assumption nobody wrote down. The tell is a design in which one VPC's resource appears in
    another VPC's route table as a destination of last resort: `0.0.0.0/0` toward a peering, a
    shared NAT, a gateway endpoint "for the estate". What survives the constraint is anything with
    an address (an instance, an interface endpoint, a load balancer), which is why the single egress
    became an explicit proxy and every spoke lost its default route. Two second-order effects to
    expect: the constraint enforces an isolation rule for free (two VPCs with no direct peering have
    no path, whatever the hub does), and it moves the whole filtering problem up a layer, where a
    proxy that will `CONNECT` to a private address is a bridge between the VPCs the topology was
    keeping apart. The repository already held the rule: Stage 3 step 6.5 wrote it down on
    2026-08-16 and `NT-4` measures it. It was known, tested, and still designed around, because it
    lives in a stage file nobody re-opens while drawing a new topology.

45. **A default that reaches the internet is a dependency nobody declared — and removing the route
    is what turns it from invisible into fatal.** (2026-09-05, reviewing Stages 7-15 against the
    single-egress design.) Three of one stage's six documentation corrections were the same shape.
    GitLab Omnibus enables Let's Encrypt automatically whenever `external_url` is HTTPS, and retries
    it on every `reconfigure`; on a `.internal` name behind a proxy that is a failing reconfigure,
    for ever, and the failure names ACME rather than the design. ECR's pull-through cache documents
    that the first pull *"may require a route to the internet"*, and offers as remedy a public
    subnet with an internet gateway, the thing the design removed. A `PythonOperator` in a workflow
    whose workers AWS documents as having *"no route table to a NAT device… nor an internet
    gateway"* has no path to PyPI. A managed component's convenience defaults were written for an
    estate with egress, so each is a latent outbound call, and a design that removes the route
    converts a silent success into an unexplained failure. It surfaces late: the proxied estate
    works for everything anyone thinks to test, and the defaults fire on the paths nobody drives by
    hand (a renewal, a first pull, a cold start). Three habits, only the third cheap: read a
    product's defaults page, not only its configuration page, before putting it behind a proxy; make
    the refusal legible on purpose (an explicit proxy answers 403 naming the host, which is a
    finding, where a missing route answers with a timeout, which is not: Lesson 42); and prefer a
    lint over a runtime discovery wherever the dependency is expressible in the artifact, which is
    why the workflow lint rejects an operator rather than the network rejecting a packet.

46. **A command whose output you redirect or pipe hands you the exit code of the pipe, not of the
    command — and the next step then runs on a failure you never saw.** Three times in one session
    (2026-09-06, Stage 6b/6c): a `git commit … | grep` swallowed a hook failure and the `git tag`
    that followed landed on the wrong commit, burning a published tag that a runbook forbids moving;
    a pair of `terraform apply … >/dev/null 2>&1` left two hosted zones silently uncreated,
    discovered only because a later listing was short; a `git commit && echo pushed` reported
    success while the commit had been rejected. The carelessness is about the shell, not the
    command: `cmd | grep` exits with `grep`'s status, `cmd >/dev/null 2>&1` throws away the sentence
    that says what happened, and `&&` then chains off a truth that is not the one you meant. Never
    chain a consequential act (`tag`, `push`, a second `apply`) onto a command whose output you
    filtered: run it, read it, then act. Where a loop must summarise many commands, have it print
    the exit code beside each line rather than the output it matched. The expensive half is that the
    failure is discovered later, attributed to something else, after the intermediate state has been
    published.

47. **A process waiting on stdin looks exactly like a slow one, and the lock it holds makes the
    symptom appear somewhere else entirely.** A `terraform plan` was backgrounded with one generated
    variable missing; with no terminal to prompt at, it waited eleven minutes holding the S3 state
    lock, and every reading of the problem came from other commands, in other slices, failing with
    `Error acquiring the state lock` and naming a lock id, a host and a timestamp that explained
    nothing. The diagnosis ran backwards: find the lock, find the process, discover it is blocked
    rather than slow, then find the missing input. `-input=false` is the whole fix; it converts an
    unanswerable prompt into an immediate, self-describing error, and it belongs on every
    non-interactive plan and apply, not just the backgrounded ones. Any tool that can ask a question
    must be told it may not, before it is run somewhere it cannot be answered. Cheaper still: when a
    lock error names a timestamp, look for a live process before force-unlocking, because an
    orphaned lock and a running command have identical error text and opposite correct actions
    (Lesson 13, at the level of an operator).

48. **A name that another account resolves by is a cross-account contract, and no id-shaped gate can
    see it move.** Stage 6c step 1.1 re-labelled a VPC's `Name` tag; its gate was *"any id in the
    replacement list stops the step"*, every id was unchanged, and the step passed. Two other
    accounts looked that VPC up by tag (`data "aws_vpc"` with a `tag:Name` filter), and from that
    apply until somebody happened to run a plan in one of them, both were broken with `no matching
    EC2 VPC found`. The failure surfaced through an unrelated command in a different account, hours
    later. Lesson 3 says a resource moved across a boundary invalidates every condition that
    referenced it; this is its quieter half, a resource that did not move at all, whose name did,
    with the citation living somewhere the change's own review never opens. The trigger is a rename
    of anything selected by tag, name, alias or path rather than by id. Before applying one, grep
    the whole tree for the old string, and treat every hit in another account's slice as part of the
    same commit.

49. **A comment saying a knob is never turned is a claim about the callers that existed when it was
    written.** `vpc-egress`'s `core_services` reads *"Overridden never — the per-role differences go
    in `extra_services`"*, and it was right: every caller served a VPC people work in, where those
    eight endpoints are what a notebook cannot function without under design B. Then a VPC arrived
    with no workload at all, and obeying the comment would have billed 0.080/h of interface
    endpoints for a network nothing runs in. The comment did not become wrong; its premise stopped
    applying, the same shape as a vendor "required" travelling without its premise (Lesson 41) and a
    rejected-on-cost option going stale (Lesson 7). An absolute in a module reads as a constraint
    and is only a default with an argument behind it, so the argument is the thing to re-read; when
    it does not apply, override it with the exception written where the override is, not where the
    comment is. A module that meant it would have made the value a `local`.

50. **A check written to a stage's final expectation is red for every pass until that stage ends —
    and a check that is red for four passes is a check nobody reads on the fifth.** Four instances
    in two days (2026-09-05/06): `deploytargets.py`'s `DT-8` compared a Staging mirror against the
    lake and reported `DIVERGES` because Stage 9 has not built the mirror; it had never been green,
    only skipped, and the moment a profile made it runnable it went red and would have stayed so
    through four stages. Stage 6c's `1.5` would fail on three internet-gateway routes that pass 5
    removes; its `NT-12` would fail on a zone family step 2.6 retires; its `NT-11` would fail
    between the two steps that create a peering and route it. A stage is a sequence, so "the
    expectation" is a moving target, and a check asserts a single value. Three ways out, in order of
    preference: give the check a discriminator that separates *"not built yet"* from *"built wrong"*
    (`deploytargets.py`'s `built` flag is the pattern; the signal is usually the presence of any
    object the later stage creates); write the check at the pass that makes it true, which costs
    only the discipline to leave a gap in the plan; or name the intermediate state as a dated,
    expected exception that a named step removes. The fourth option, what happens by default, is
    never acceptable: ship it red and rely on a human to remember why. *"The thing is missing"* and
    *"the thing is wrong"* are opposite findings, and a check that gives them one verdict has
    stopped being a check (Lesson 13, over time rather than over outcomes).

51. **Two intents sharing one list stay identical until the day they must differ — and then a change
    made for one silently makes it for the other.** Lesson 33's mirror, and the more dangerous half:
    33 warns that one intent enforced in two places diverges; this is two intents enforced in one
    place, which never diverges and cannot express a difference the design later requires, so the
    first change that needs one takes it from both. Stage 6c step 3.1 retired a peering, and the
    same `local.peer_vpc_ids` that named who a VPC peers with also named whose VPC its DNS zones are
    associated into. Those were the same set for three stages. Left conflated, the retirement plan
    would have destroyed a zone association nobody was thinking about, inside a plan whose headline
    was peerings, and it would have read as correct in review because every line in it was about a
    peering. The tell is a list whose name answers one question while a second reader asks it
    another (`peer_vpc_ids` consumed by a `zone_peer` local). The test: name each consumer and ask
    whether a row could ever be true for one and false for the other. If yes, the list is two lists
    whether or not it has diverged yet; *"a DNS association is not a path"* is the sentence that
    made this one obvious. Second instance, 2026-10-12: `production/registry/`'s output
    `ecr_repository_arns` fed both the build runner's push statement and Sandbox's SageMaker image
    role. Stage 7 step 5.b added `awsds-prod-ecr-app-etl` for the runner, and the next plan of
    `sandbox/dev-env/` proposed granting the image role read on it; the role now names its two
    repositories by key.

52. **A wait whose only exit is success waits forever once the thing it waits on is gone — and its
    silence is indistinguishable from patience.** Stage 6c step 4.8 polled two `until` loops for a
    cloud-init line on instance `i-0b04…`; the next step `-replace`d that instance, and both loops
    went on asking a terminated host for its console output every 15 and 20 seconds, indefinitely.
    They were found by the user noticing, not by anything in the repository, for the second time in
    one session, after the 3h33m `terraform plan` of Lesson 47. Same symptom, unrelated causes: one
    was blocked on stdin, this one was polling a corpse, and from outside both look like work in
    progress. The defect is the loop's shape: an `until <success>; do sleep; done` has no branch for
    the world changing underneath it, so every failure mode collapses into "not yet". The `Monitor`
    tool documents the same trap for event filters (*"if this process crashed right now, would my
    filter emit anything?"*), and an `until` loop is that question with the answer fixed at no. Give
    every wait a second exit (a deadline, or a check that the subject still exists) and prefer a
    condition on something that outlives the step: `terraform output -raw instance_id` re-read each
    round, never an id pasted at the top. The estate-level guard this argues for does not exist:
    nothing looks for a `terraform` process older than an hour, a `.tflock` with no live owner, or a
    poll loop outliving its subject, and two incidents in one session is the evidence for it.

53. **Two systems that express the same intent in the same-looking syntax are not translatable by
    transcription — and the failure is a refusal that reads exactly like a missing entry.** Stage 6c
    step 4.9 moved an allow-list from Route 53 DNS Firewall to Squid. Both take domain names; both
    use a leading token for "and subdomains"; the meanings do not line up. The DNS Firewall lists here
    carry `example.com` and `*.example.com` both, because no AWS page says what either matches alone
    (`SUP-075`). In Squid `example.com` is that exact host and `.example.com` is the domain and every
    subdomain, so `.example.com` alone is the whole answer, and listing both is fatal.
    Transcribing the asterisks would have produced entries matching nothing; transcribing the pairs
    took the proxy's first boot down to an empty allow-list. The two syntaxes agree on the easy
    cases (a bare hostname works in both), so a spot check of five entries passes and the sixth
    differs. Translate by asking what each side means by "covered", entry by entry, and put a gate
    on the collision the target rejects; a list that came from another system carries its grammar
    in, and every future addition copied from that side carries it in again.

54. **A program that has never been run is a claim, and `validate`, `render` and `run` are three
    different verdicts — passing the first two says nothing about the third.** Stage 6c pass 4 wrote
    a module, two slices and three templates. `terraform validate`, `tflint`, `checkov` and a
    careful re-read were green on every one, and seven defects were still there. Three fell out when
    the templates were rendered: `+` is arithmetic and not concatenation in HCL; `%{` is
    `templatefile`'s directive marker and collides with Squid's own `strftime` escape, and then with
    the comment written to explain the first collision; a "revert" path deleted the new file while
    the old one was already overwritten. Four more needed the thing to run on a host: an allow-list
    that would not parse, an error the script swallowed, a State Manager association that raced
    `dnf`, and an instance size that fit the steady state and not the build. None is exotic; they
    are the ordinary distance between "the syntax is well-formed", "the output is what I meant" and
    "the world accepts it". Render every template with real values before applying (a throwaway
    `templatefile` in a scratch directory costs one minute), and treat the first successful boot,
    not the first successful apply, as the moment a `[D]` slice is evidence rather than intent.

    Stage 6e, 2026-09-12, adds the case where `validate` is not silent but affirmative. `vpc-egress`
    v0.12.0 to v0.14.0 built each endpoint's policy with
    `scope == null ? st : merge(st, { Action = scope })`, whose branches disagree on the type of one
    attribute - `"*"` against a list of strings. `terraform validate` answered `Success!` in the
    module directory and again in `sandbox/egress` fully initialised at the tag, because a
    statement's type stays dynamic while the keys of a `for` over a computed map are unknown. They
    are known at plan, and the same directory then produced the error once per endpoint on the first
    `make up`. Neither `make check` nor the commit hooks read a plan, so three module versions
    reached origin and a caller was committed against them with no gate that could have seen it. A
    module change is exercised by planning a caller against the local path (`terraform-changes.md`
    Recipe B step 1), never by validating it.

    Stage 6i, 2026-10-11, adds a procedure documented for an environment it had never run in. The
    runbook's J1 told the reader to run `package-uv-job.py` from a clone "in a space, where uv and the
    project's storage are both at hand", and every measurement behind it was the laptop's. The first run
    in a space stopped before the script's first line, on the repository's `.python-version`
    (Lesson 65), and past that the space had no CPython 3.13 that uv could find. A sentence naming an
    environment is a claim about that environment until a run there makes it a reading.

    Stage 8, 2026-10-15, adds a job that cannot run before the release it gates. `awsds/dev-env`'s
    `release-gate` runs only on a protected tag, after a steward starts it by hand. GitLab's CI Lint, the
    offline check and every branch pipeline were green, and the job's first run was the release
    `default-v0.7.0`, after a 16-minute build: bash stopped on an apostrophe inside
    `${BASE_DIGEST:-...}`, and the registration behind it was skipped. The fix needed a new tag and a new
    build. A lint reads the YAML and no shell, so `check-gitlab-ci.py` now reads every script item with
    `bash -n`; a job that only a release can start is read offline, or its first run is the release.
    The same release met a configuration proven by the wrong reader. The deploy runner's boot checked
    its own AWS profile with the AWS CLI, which ignores a `credential_source` that has no `role_arn`,
    while the registration reads it through Terraform, which refuses that shape. A run of Terraform on
    the laptop found it before the gate. A file read by two clients is proven only for the client that
    read it.

55. **A refusal the sender cannot see is indistinguishable from silence — and the refusal is real.**
    [Lesson 42](#) separates a permission failure, which is a response, from a network failure,
    which is the absence of one. This is its mirror and the harder case: there is a response, and
    the sender discards it by policy, so it observes absence anyway. Stage 6c step 6.1, 2026-09-07.
    The VPN host's `FORWARD` chain rejects every tunnel packet not bound for RFC1918 with
    `icmp-admin-prohibited`, and this repository's runbook predicted the client would see *"a fast
    refusal, not a timeout"*. The client saw `curl: (28) Connection timed out after 15006 ms`. Both
    are true: measured the same hour, the reject rule had fired 8453 times. The mechanism this
    lesson first named, *macOS ignores an ICMP unreachable arriving mid-`connect()`*, was wrong;
    step 6.4 measured the real one the same day. The host rate-limits its ICMP errors per
    destination (`icmp_ratelimit`), and a laptop whose background applications are refused several
    times a second starves the bucket: of 27681 rejected packets the host had spoken 4366 and
    silenced 23318 (`OutRateLimitHost`), so a given SYN gets its ICMP or does not by the luck of a
    token, and when one arrives macOS honours it at once (`curl: (7) … after 194 ms`). The sender
    still cannot tell a starved refusal from a black hole. What generalises is where the evidence
    lives: not in the client's error, which has nothing to read, but in the counter on the refusing
    side, and a packet count is also what separates *the rule is present* from *the rule is hit*.
    When a control is expected to answer rather than drop, write the verification against the
    enforcing end, and treat any prediction about what the sender will observe as a claim about
    someone else's stack, which this project measures rather than reasons about.

    Stage 6i decision 7, 2026-10-11, is the same shape one layer up. A workflow with a `Code` object
    failed before its first task with "Execution environment preparation failed due to an internal
    server error", which names no control, no principal and no bucket. The refusal was real, and it
    lived on the refusing side: the VPC's S3 gateway endpoint denied `airflow-serverless.amazonaws.com`'s
    `GetObject` of the service's code snapshot, and only a trail of network activity events recorded it
    (`VpceAccessDenied`), naming the bucket, the principal and the policy type. The sender's error had
    nothing to read; the enforcing end's log was the reading.

56. **A configuration line that names a capability the surrounding configuration does not have is
    inert, and it reads exactly like a working control.** Stage 6c, 2026-09-07. Every client config
    in this estate carried `AllowedIPs = 0.0.0.0/0, ::/0` from the first day, and three documents
    (the runbook, the stage file, the objectives' reading) described IPv6 as *"deliberately
    black-holed"* on the strength of it. It was not routed anywhere: `wg-quick` installs routes only
    for the address families the interface has an address in, and the `[Interface] Address` line was
    IPv4-only. So `::/0` selected nothing, no IPv6 entered the tunnel, and every IPv6-capable
    application on the device went out of its own uplink, outside the tunnel, the proxy and the
    access log. Nine established connections were doing it, including the one carrying the session
    that found it, and the discovery came from the user noticing that a chat kept working while
    nothing else did. The tell is a directive that depends on a second setting to mean anything,
    where the second setting lives in a different part of the same file, or a different file, and
    has a permissive default. `AllowedIPs` needs `Address`; a Squid `http_access allow src dst`
    needs the `dst` acl to exist; a masquerade rule needs a route to send it traffic (Lesson 28's
    shape one layer down). Verify a routing directive by reading the routing table, never the config
    that was supposed to produce it: `netstat -rn -f inet6` answered in one line what three
    documents had asserted for three weeks.

57. **A paraphrase in a plan becomes the specification, and it is the plan's own words that make it
    look authoritative.** Stage 6c step 4.9 wrote *"the tunnel range carries the institutional web
    filter — what a person on a company laptop may reach"*, and told the executor to seed it from a
    vendor's table. `objectives.md` says the opposite in two places: the client's internet is
    monitored, and *"the restriction is on the SageMaker-managed compute, never on the user's
    (client's) machine"*. Because the proxy's configuration is default-deny, *"filter"* was
    implemented as an allow-list, and the client's internet ended up stricter than the compute's,
    the requirement inverted. Nobody noticed until a browser tried it: the AWS console opened and
    nothing else did. `CLAUDE.md` already carried the rule that would have prevented it (the
    objectives are *"the specification a stage is measured against, so it is summarised nowhere"*),
    and the summary was written anyway, in the file an executor opens. An institutional web filter
    is a deny-list over an open default; the paraphrase dropped the shape and kept the word. Before
    implementing a step that restates a requirement, open the requirement. The tell is a step that
    explains why rather than only what: an explanation is a paraphrase, and a paraphrase of a
    specification is a fork of it. A vendor's sentence forks the same way. ECR's page says the
    creation role *"must be provided when using repository tags and/or KMS in the template"*;
    `registry/cache.tf` carried it as *"a CMK in a creation template needs a custom role"*, kept the
    tags, and every first pull through the cache read `not found` (Stage 7, 2026-10-12). A session's
    brief forks the same way: the brief for Stage 21's 4.5 asked for *"the stage's recommendation"*, and
    the stage file held none; its one sentence on the item framed the narrower option as a reading in
    itself, while the user's rule for that stage's recommendations pointed at the wider one (2026-11-22).
    A lesson forks too. On 2026-11-22 a peer session carried Lesson 79 as a rule that applies come from
    `main`, which would have merged PR #108 before decision 17's SCP apply and its invocations, putting
    model ARNs no invocation had proven on `main` for another session to apply (Lesson 69). The lesson
    says to plan from the tree that applied, or after the merge; its text settled it (Stage 6e).

58. **Data and code can share a delivery path and still have different costs, and the one that
    reports success is the cheap one.** Stage 6c, 2026-09-07. The proxy's allow-lists are `[P]` data
    in an SSM parameter, re-rendered onto the host by a State Manager association every half hour, a
    design bought so that a list edit needs no host replacement. A change of shape to those lists
    needed a change to the renderer, and the renderer is a script written by user data: `[D]` state
    on the disk. The parameter was updated, the association was triggered by hand, and it reported
    `Success`, for running the old script perfectly. The new plane did not appear, and the only
    evidence was the old `jq` expression still on the host. A reload path covers the artefacts it
    was built for and nothing else, and its success is a statement about the mechanism, not the
    outcome. Name the two classes where the mechanism is documented (this reaches the host in thirty
    minutes; that one needs a new host), because the failure is silent in the most convincing way
    available: a green status.

59. **Changing where a value is read from can change when it is knowable — and every guard that
    reads it moves with it, silently.** Stage 6d step 8.8, 2026-09-09. The `NO_PROXY` generator was
    repaired by reading `aws_vpc_endpoint.dns_entry` (every name an endpoint answers for) instead of
    `data.aws_vpc_endpoint_service.private_dns_name` (the service's one canonical name). Correct on
    the question it was asked, with a second effect nobody was asked about: a data source is known
    at plan time and a resource attribute is not. The DNS Firewall coverage precondition, one file
    away and reading the same local, stopped being evaluatable at plan on any VPC whose endpoints
    did not exist yet. Terraform did not complain; it deferred the condition to apply and printed a
    clean plan. Measured on a torn-down slice: `20 to add`, `no_proxy = (known after apply)`, and
    nothing raised, where the same code with a missing family used to fail before a single resource
    was touched. The repair had produced Lesson 39, the strict validator arriving one act late, in a
    step written to remove a different defect. A reading has two properties, its content and its
    timing, and a change of source usually changes both. The fix kept both readings: the narrow,
    early one beside the complete, late one, as two conditions naming their own reading, so a
    failure says which half found it and whether a plan could have found it at all. Before swapping
    the source of a value, list what else reads it and ask when each needs an answer.

60. **A full-replace update API turns every field you did not pass into a deletion — and the
    object's creator may have injected state that no field of that API can restore.** Stage 6d,
    2026-09-10. `mwaa-serverless update-workflow` was called with three of its eight fields, to
    change one line of a workflow's definition. It dropped the `NetworkConfiguration`, the two
    subnets and the security group that had put the workers in the private tier since the workflow
    was made, and replaced the logging configuration with a service default, orphaning a log group.
    Both were recoverable by re-passing them; a third loss was not. The workflow had been created by
    the portal, which injects the domain and project into the worker's environment, and the API
    update severed that: the next run died on `Project ID not found in environment`, with no field
    in `update-workflow` to put it back. It had to be re-expressed inside the definition. The tell
    was an absence, and it needed a negative control: the task failed in seven seconds with no event
    in CloudTrail at all, where the same failure a fortnight earlier appears twice, and the trail
    was proven current by finding the operator's own calls in the same window. A failure that
    reaches no API is a failure before the API, which is where a dropped network configuration
    lives. Two habits: read the whole input skeleton before calling any `update-*` and pass every
    field the object currently has (`--generate-cli-skeleton` beside a `get-*` is the diff); and
    treat an object authored by a console or a portal as jointly owned, since the API is not the
    same surface, and the part you cannot see is the part it will not give back.

---

## Lesson 61 — a procedure that depends on a file it did not create runs only for its author

**What happened.** Twice on 2026-09-10/11, a hand-over named a file in `$HOME/tmp` that an earlier
sitting had produced: first the domain settings kept as a rollback, then a detach file generated in the
assistant's own session. Both commands were correct and neither was runnable — the first because a
rollback is only true while nobody else has written, the second because the file was simply gone by the
time it was needed.

**Why it is a class rather than a slip.** A procedure is written by somebody who has the file in front
of them, and the missing step is invisible from there: the author's own shell is the hidden input. The
failure lands on the next person, or on the same person a week later, and it lands at the moment the
procedure is being trusted.

**The rule.** A procedure names a file outside the repository only when the procedure itself creates it,
in a step the reader can see. The generating command and the consuming command travel together. A file
kept from an earlier step is a rollback for that sitting and an input to nothing.

**Where it bites hardest**: a full-replace API, where the stale file is not merely unavailable but
*wrong* — it overwrites the present with a picture of the past, and no error names the fields it
dropped (Lesson 60's neighbour).

## Lesson 62 — an absence is evidence only when the instrument would have shown the presence

**What happened.** Twice on 2026-09-11, inside one hour, a conclusion rested on silence and the silence
was the instrument's rather than the world's. First `ls ~/.vscode-server/bin` returned nothing and was
read as *no Microsoft server in the space*: the current layout is `~/.vscode-server/cli/servers/Stable-<commit>/`
and six node processes were running out of it. Then eight hours of the proxy's access log carried no
Microsoft hostname, read as *the server never came through the proxy* — the log lags its own events by
minutes, the window's last line was 16:00:20Z, and the three `403`s on `update.code.visualstudio.com`
were stamped 16:02:19Z onward. Both reversed on the next query, and both had already been written down.

**Why it is a class rather than a slip.** The rule for one half of this was already in the repository:
[`log-debugging.md`](runbooks/log-debugging.md) §7.4, *absence is a verdict only with a positive
control*, written for a quiet client. It was not applied, because neither reading looked like a log
reading in need of a control — one was an `ls`, the other a query that had worked all day. An instrument
answers *nothing matched in what I hold*, and its two ways of holding nothing are **coverage** (the wrong
path, the wrong group, the wrong field) and **currency** (the right place, too early). The second was new
here: a positive control taken from an earlier minute says nothing about the minute in question.

**The rule.** Before a conclusion rests on an absence, state which instrument would have shown the
presence and check both of its halves: a positive control in the same channel — a name known to be there,
a path known to exist — and, for anything time-bounded, the newest entry's timestamp read against the
event being asked about. `filter-log-events` never answers *it did not happen*. §7.4 covers the quiet
client; this adds the quiet clock, and extends both beyond logs to every probe, since a stale path
answers exactly like an empty world.

**Where it bites hardest**: when the absence is the *pleasant* answer. Both readings closed a question at
no cost and demanded no decision, which is why neither was challenged — the same evidence closed
decision due 5 twice, once wrongly. Lesson 13 is its sibling (a verification empty on both outcomes),
Lesson 42 its network form (denied is a response, never-arrived is an absence) and Lesson 30 the
reminder that a tool's failure is not a property of the world.

**A third instance, 2026-11-08** (Stage 19, pass 1's preparation). A `grep` over the logs and runbooks
for the worker's `DataZoneDomainId` printed nothing, and the nothing was written into the stage file,
the log and a PR as *no reading of this estate measured the variables on a worker*. The command had
never run: one of its paths was a zsh glob that matched nothing, the shell refused the whole line, and
`2>/dev/null` hid the refusal. The 6i log held the measurement (a task of a portal-created workflow
printed the seven variables, 2026-10-11) and `serverless-workflows.md` §O repeated it. The positive
control was one word away, the same grep for a name known to be in the file. The design change the
false absence motivated stood on another ground found afterwards, a CLI-created workflow's injection
being unmeasured and the CLI's code passing no variable, and the claim was corrected the same day.

**A fourth instance, 2026-11-22** (Stage 6e decision 17). The commercial gate refused six invocations of
the 5.5 models, and CloudTrail lookups at 02:42, 02:45 and 02:47 found no event for any of them; the empty
answers were read as delivery lag. At 03:25 the same history held Bedrock's `ListIngestionJobs` and
`GetIngestionJob` of 02:42, so the instrument was seeing the account in that window: the gate's refusal
writes no event and no CloudWatch datapoint (`SUP-427`). The trail of 2026-09-12 had held the same absence
beside the recorded successes of the same sitting, and no reading had asked whether the refusal was there.
A count of gated attempts built on the trail would read zero while sessions were being refused.

## Lesson 63 — a default is read once, when the consumer is created, and the copy outlives it

**What happened.** The `default-v0.3.0` → `v0.4.0` bump followed [`dev-env.md`](runbooks/dev-env.md) §B
to the letter: apps deleted, the domain detached, the apply read `1 to add, 1 to destroy`, the new
version's digest checked against the one pushed, the domain re-attached on both app types, re-plan
`No changes`. Every reading the chain asks for was green. Then a reading nobody had asked for:
`remote-editor-claude` still named `image-version/awsds-sandbox-dev-env/3` in its **own**
`SpaceSettings.DefaultResourceSpec`, and version 3 had just been destroyed — the resource is force-new
on `base_image`. The domain's `DefaultUserSettings` had been correct throughout and reached nothing
that already existed.

**Why it is a class rather than a slip.** A *default* looks like a live indirection and is usually a
**copy taken at creation**. The word invites the reading that consumers follow it; what they follow is
the value it held on the day they were made. The chain was written from the domain's side, where the
whole story is visible and complete, so nothing in it pointed outward at the consumers — and the
consumers are the half that grows. Every bump after this one strands one more space than the last.

**The rule.** When a bump changes something a consumer could have copied, enumerate the consumers and
read the field back from each; do not infer their state from the object that supplied it. Ask, of any
value named *default*, when it is read — at use or at creation — because that decides whether changing
it is one write or N. Where the platform offers a **mutable alias** beside an immutable id, the alias
is what survives a bump: the space next to the stranded one was fine because it names AWS's image by
`SageMakerImageVersionAlias: "4.3"` rather than by a version ARN.

**What makes it expensive.** The stranded copy is invisible from the side you are working on and the
whole procedure reports success — this is Lesson 35's shape (adopting an object invalidates procedures
and touches none of the files carrying them) meeting Lesson 33's (one intent in two places). The repair
is also where Lesson 60 would bite: the consumer's block carries fields the runbook never mentions —
`RemoteAccess`, storage, a project's S3 connection — and whether `update-space` clears what a request
omits is **not measured**. So the repair is a transformation of the live read, never a template: it is
correct whether the API replaces or merges, and a template is correct only if it merges.

**The failure is a start that does not happen.** Measured the same evening: the stranded space's app
failed to start against the destroyed version, with no fallback to the domain default. The user
repaired it in the portal and it came up with those three fields intact.

**Read again 2026-11-18.** A DataZone environment holds the same kind of copy. `test-experimentation`'s
`Tooling` environment, created 2026-10-15, stores `enableSpaces` `"true"` in its own `userParameters`. The
profile locked it `"false"` on 2026-11-18, and the owner's *Update project* re-deployed `true` with no
resource changed (`SUP-380`). Stage 6d's decision 16 (a) had planned to retire each living project's
`Tooling` domain with that press, reasoning from the profile's side; the environment was the consumer
nobody read until the press.

## Lesson 64 — a comment inside a rendered template is a host replacement in waiting

**What happened.** Stage 6g decision 1 took the proxy off its `[P]` Elastic IP: two arguments changed in
`production/proxy/main.tf` and nothing else. The plan read `1 to add, 2 to change, 2 to destroy` — the
host was going to be **replaced**, and neither reason was the address. The SSM-resolved `ami` had moved,
and `user_data` differed from what the running host carried because a **comment** inside
`user-data.sh.tftpl` had been edited in `c70e73e` and never applied: nothing had touched the slice since.
With `user_data_replace_on_change = true`, every byte of that file is the host's identity. The same
afternoon it happened again in the other direction — the first-render comment was corrected *after* the
apply, so the host now carries text the repository has replaced, and the next apply of that slice rebuilds
it. Not the next `make hub-up`: that starts a `[D]` host and never applies its slice, which is why the
debt sat through a full stop and start on 2026-09-18 without being paid.

**Why it is a class rather than a slip.** A comment in a `.tf` file is free: the plan never sees it. A
comment in a file that is *rendered into an argument* is content — `templatefile` hashes it, and a
force-new argument turns prose into a rebuild. The two files sit side by side in the same slice and read
the same way in review; what separates them is which side of the rendering boundary they are on, which
no diff shows. The cost is also displaced: the person who improves the wording pays nothing, and the plan
that proposes the replacement is read by whoever next applies the slice for an unrelated reason, against
their own change.

**The rule.** Treat every file rendered into a resource argument as deployable code: `templatefile`
inputs, `user_data`, cloud-init, a rendered proxy or agent configuration. Editing one for prose is a
decision about a replacement, so either accept it and write it where the next operator reads it, or leave
the text alone. And when a plan proposes a replacement, **attribute each forcing argument before
applying** — the reason may predate the change in front of you by several commits.

**What makes it expensive.** The repository cannot answer the attribution question, because the drift is
between the tree and AWS: `describe-instance-attribute --attribute userData` reads what the host actually
carries and settles whose edit is pending. Here the replacement was harmless — the proxy is stateless,
rebuilt from this template at every boot, and its address is no longer `[P]`. On a host that keeps
anything, this is Lesson 4's shape arriving through a comment.

## Lesson 65 — a repository-wide pin is a claim about the machine it was written on, and every script inside it carries it

**What happened.** Stage 6i step 3.6, 2026-10-11. `package-uv-job.py` declares `requires-python >=3.11`
in its inline metadata and runs under the shebang `uv run --script`. In a space it stopped before its
first line: "No interpreter found for Python 3.14". The 3.14 was the repository's `.python-version`,
written for the tooling project at the root, and uv reads that file from the script's folder upwards,
wherever the command is typed, so running from another folder failed the same way. The house image sets
`UV_PYTHON_DOWNLOADS=never` by decision, so the space could not fetch 3.14, and the only interpreters on
uv's search path were the distribution's 3.12. Past that pin, the project's own `.python-version` (3.13)
stopped the inner `uv export --locked` the same way, in a simulation of the space.

**Why it is a class rather than a slip.** A tool's configuration file is found by location, never by
intent: `.python-version`, `.terraform-version`, `.tool-versions`, a tool table in `pyproject.toml`. A
pin written for one environment binds every environment the repository is carried to (a space, a CI
runner, CloudShell), and the machine that wrote it always satisfies it, so no local run can show the
failure. When the failure arrives it reads as the target environment's defect, "no interpreter found",
and the remedy it suggests, allowing downloads, undoes a decision the target environment made on
purpose.

**The rule.** A script meant to run in more than one environment states its own requirement where the
tool honours it over the repository's (here `--python >=3.11` in the shebang), and names the interpreter
it needs where the environment has one the tool cannot find (`UV_PYTHON` to the house environment's
interpreter). Before a document says a procedure runs in an environment, it is run there once
(Lesson 54).

**What makes it expensive.** Nothing in the repository looks wrong: the pin is right for the laptop, the
script's metadata is right for the script, and the image's setting is right for the image. The failure
lives in their combination, in the one environment none of the three was tried in, and the first person
to meet it is the reader the document was written for.

## Lesson 66 — a control on a request's parameters binds whoever makes the request, never the role the request passes

**What happened.** Stage 9 step 3.5, written 2026-09-05, moved `DenySageMakerJobsOffVpc` and its siblings
from the persona permission sets onto the job-execution roles, as a permissions boundary, so that "a job
this role can run" would always carry a `VpcConfig`. Read against the executed stages on 2026-10-11, the
measurements said otherwise. 6d's notebook task was refused with *"explicit deny in a permissions
boundary"* naming the **calling** session's boundary, and 6i's processing job was accepted on the caller's
policies. `sagemaker:VpcSubnets`, `sagemaker:NetworkIsolation` and the rest describe the `Create*Job`
request, and IAM evaluates a request against the principal that sends it; the job's role is a parameter of
that request, passed and never the sender. In Production the sender is a workflow's execution role or a
deploy role, so a boundary on `awsds-prod-job-exec` would have bound nothing, and the failure would have
been silent: the job runs, off the VPC.

**Why it is a class rather than a slip.** Every API that launches work under another identity has this
shape: `iam:PassRole` designs, a Glue job's role, an ECS task role, a Step Functions state machine's role.
The control that limits *how* the work is launched sits on the launcher; the control on the passed role
limits only what the work does once it runs. And the account where such a plan is first measured is often
the one where the two identities coincide, as Sandbox's project role is both the caller and the job's role,
so the measurement agrees with the wrong design.

**The rule.** Put a control on a request's contents where the request is made: on every principal that can
make it, or above all of them, in an SCP. Before reading a measurement as confirming such a control, name
the caller and the passed role separately, and check whether they were the same principal when it was
taken.

**What makes it expensive.** The mistaken control reads as stricter than the right one, since it sits on the
role closest to the data, and nothing refuses: the job that should have been denied simply runs.

## Lesson 67 — whoever can make a machine run code holds the machine's role

**What happened.** Stage 7's runbook created the build runner as a GitLab **instance runner**. The runner's
instance role pushes to the three image repositories, and any job on the host reads that role's
credentials through the metadata service, at the hop limit a containerised push needs. With sign-up open,
any account that could reach GitLab could register itself, create a project, run a job on the instance
runner and push an image into `awsds-prod-ecr-dev-env`, around the protected tag `*-v*` that Stage 8's
release gate rests on. Caught on 2026-10-12, before the runner existed: it became a **protected project
runner** of `awsds/app-etl`, linked to `awsds/dev-env` and locked to those two projects.

**Why it is a class rather than a slip.** A machine credential is held by every piece of code the machine
will run, so its real principal set is decided by whatever schedules work onto the machine. For a runner
that is GitLab: the runner's scope (instance, group, project), whether it is protected, who can push a
protected ref in the projects it serves, and who can create projects there. None of those settings is IAM,
and none appears in a policy, an access analysis or a plan. The same shape holds for Stage 8's deploy
runner and its three deploy roles, for a SageMaker space and its project role, and for an MWAA worker.

**The rule.** For every host that carries a role, write down who can make it run code, and treat that set
as the role's principals. A gate in the scheduler (a protected tag, a protected branch) controls the role
only if no unprotected path reaches the same host.

**What makes it expensive.** The gate keeps working: the tag stays protected and its settings page reads
correctly, while the credential it was meant to guard is reachable around it, and nothing refuses.

## Lesson 68 — an `[E]` host's first boot runs every session, so what it reads unpinned is a release and what it reads without waiting is a race

**What happened.** Stage 8, 2026-10-16, `production/runners/`: three defects in one day, all in the first
boot of hosts that `make gitlab-up` creates and `make gitlab-down` destroys. The test runner, created in
the same apply as its role and instance profile, read the CA root 28 s later and met `NoCredentials`;
its boot stopped there, the apply had already reported success, and runner #4 never registered, which
its serial console showed that evening. The deploy runner installed `gitlab-runner` 19.4.1 on
2026-10-13 and 19.5.0 on 2026-10-16 from an unchanged line, against a 19.4.2 server. And an Amazon
Linux release moved the AMI parameter at 20:01 UTC, so the next plan, written to replace one runner,
replaced three.

**Why it is a class rather than a slip.** A `[P]` or `[D]` host boots once per build: the person building
it meets its races, and its versions are fixed on the day it was built and then held (`production/tooling/`
installed CE 19.4.2 on 2026-10-12 and holds its AMI and user data with `ignore_changes`). The hold keeps
the host, never the template: the next first boot is a rebuild, and for GitLab the rebuild is the restore,
which GitLab refuses unless it installs the backup's release (Stage 7 decision 10, read 2026-10-16 while
CE 19.5.0 was the newest). D11 makes an
`[E]` host's first boot a recurring event, and each session's boot meets a new package index, a new
image and a new IAM timing with the same template. A boot that passed once is one sample. Its reads
come in three kinds, each failing its own way: a dependency it must wait for (its own role, the GitLab
it registers with) loses a race some sessions; a version it installs (a package's newest) moves with no
diff in the repository; and an input the plan resolves (the AMI parameter) turns every plan of the
slice into a release.

**The rule.** For each read in an `[E]` host's boot, name its kind. Wait for a dependency with a
deadline that fails loudly, the host's own identity included. Pin a version the host's behaviour
depends on, with the coupling it must keep written beside the pin (here, the server's major.minor; for
GitLab itself, the release its backups were made by).
Hold an input that only ages, so it is read when the host is created and never by an unrelated plan.

**What makes it expensive.** The apply's verdict is about the instance, not its boot: `Apply complete`
and a running host that bills while registered as nothing. Each failure is also intermittent or
silent: the race loses some sessions, the version drifts with no commit, and the replacement arrives
inside a plan written for something else.

## Lesson 69 — two stages' unapplied changes to one slice become one apply the moment both are on main

**What happened.** 2026-10-18, `sandbox/sagemaker/`. Stage 17's pass 1 put `MLflowApp` into
`sagemaker-prereqs-v0.5.0` and waited on its 1.1, a portal reading the user takes before the blueprint
exists. Stage 11's `TM-21` put the project key's organization condition into `v0.6.0`, built on `v0.5.0`,
and its threat-model row said it applies "unless Stage 17's step 1.3 applies first". Both PRs merged; the
caller pins `v0.6.0` and takes the module's default roster, so the slice's only possible plan is `2 to add,
1 to change`, and the security fix waits on a portal reading of another stage.

**Why it is a class rather than a slip.** A tag is cut from the commit before it, so a later version carries
every earlier one; each stage's text describes its own half and stays true on its branch. The coupling
appears only on main, where nothing reads the two stages together.

**The rule.** Before tagging a module whose previous version is unapplied in a caller, read who waits on that
version and say it in both stages: the apply is shared, and so is the condition each one waits on. Where the
two must land apart, cut the second change from the version that is applied, not from the newest tag.

**What makes it expensive.** The plan is the only reader that shows it, and nobody plans a slice whose change
is waiting.

## Lesson 70 — a refusal attributed to the identity's class was a membership, and memberships change in a portal nobody watches

**What happened.** `datazone list-connections` refused `InfrastructureAccess` three times (2026-09-21 to
2026-10-10), and 6h recorded it as a property of the identity: the infrastructure user is not a project
member, so `WH-9` became a permanent note and `EXC-17` an object no instrument reads. On 2026-10-15 a
portal act added a group profile whose role is Sandbox's `InfrastructureAccess` as a contributor of both
projects, and on 2026-10-18 the same call answered from Sandbox's profile and stayed refused from Data
Governance's.

**Why it is a class rather than a slip.** A service with its own permission layer decides on state it holds
(Lesson 28's second grant), and that state is edited in a console, by a person, with no plan and no diff. A
refusal read as "what this identity is" outlives the state that produced it.

**The rule.** Record such a refusal with the state it depends on ("not a member of the project, read
<date>"), and give the note a revision trigger the instrument can read, here the projects' memberships.

**What makes it expensive.** The change is silent in both directions: nothing announces the new access, and a
permanent note stops anyone from re-trying the call that would show it.

**Read again 2026-11-18.** Stage 6d's `SageMakerAIDomain` pilot was rolled back in the portal on 2026-10-31
(`DeleteEnvironment` in Data Governance at 00:29:20 UTC, then the domain, its space and its user profile
deleted in Sandbox within 21 seconds), and no record said so for 18 days: the log's entry of 2026-10-31 still
described the domain with its spaces, and step 2.7 was planned around a pilot project holding both domains.
CloudTrail was the only witness, read when 2.7's first step listed the domains. A portal act deletes as
silently as it grants, so a plan that reuses an object a portal can touch lists it first.

## Lesson 71 — a lint that prints `ok` for a clause its invocation leaves unchecked reads as a pass on every clause

**What happened.** Stage 8, 2026-10-18. Step 5.6 lists eight clauses for the D28 workflow lint, and
`app-etl`'s CI runs it as `lint .`, which prints `ok: 6 arquivo(s)` or one line per refusal. Reading the
tool at `3c1708e` found clauses that this invocation leaves unchecked and says nothing about: (d) and
(h)'s comparison with the release's manifest have no rule at all, and (e)'s repository, (f)'s instance
type and (f)'s volume key need `--image-repository`, `--instance-type` and `--promoted`, of which the
pipeline passes none and the last refuses a folder. A `dev-env` image by digest and a job with no volume
key both read `ok`. The clauses were written from the design (Lesson 57's neighbour); the pipeline's line
was written from the tool's default.

**Why it is a class rather than a slip.** A gate's verdict is one word for every clause, and a clause a
mode skips does not print "skipped": `ok` means nothing was refused and reads as nothing is wrong, which is
Lesson 13 inside one command. The clause list and the pipeline's line are two documents about one
behaviour, and no step reads them together; the options that switch a clause on are what the pipeline's
author did not think to add.

**The rule.** For each clause of a gate, name the invocation that switches it on, and read the pipeline's
command line against that table: a clause the line leaves off is written in the plan as a gap, with its
owner. Prove each clause with a deliberate violation run through the pipeline's own invocation, never
through the most thorough one (Stage 8 verification xiv says which option each row needed).

**What makes it expensive.** The gate stays green while the thing it was written to refuse goes through,
and the first reader to notice is a person looking at a rendered file.

## Lesson 72 — an action left out of the policy you write is not denied to a principal that carries policies you do not write

**What happened.** Stage 6h, 2026-09-21 to 2026-10-18. Step 2.2 wrote the project role's warehouse
policy without the `redshift-data:` family, and the stage recorded the consequence as a fact: *"the JDBC
path is open and the Data API path is not granted"*. Verification i left the boundary's answer for the
family unread, and decision 8 argued the wide tag on the strength of layer 2. The policy simulator, run
on 2026-10-18 for 5.3, read the project role `allowed` for `redshift-data:ExecuteStatement` on the tagged
workgroup: AWS's `SageMakerStudioProjectUserRolePolicy` v75, which the blueprint attaches to every project
role, grants the family and `GetCredentials` on a workgroup tagged with the caller's project,
`GetCredentials` on any workgroup through `sqlworkbench` or the Data API, and both on any workgroup
carrying `for-use-with-all-datazone-projects=true`. The omission had closed nothing for a month.

**Why it is a class rather than a slip.** An omission is a control only on a principal whose every policy
the author writes. The project role carries five AWS-managed documents and one of this repository's (open
question 22), so what it may do is their union, and a family left out of the one is granted or not by the
five. Lesson 11 one layer down: the author of the *other* policies decides. And Lesson 20's mirror: the
allow nobody here wrote is attached and exercised, while the deny nobody wrote is imagined.

**The rule.** A claim that a principal lacks an action is made about the principal, never about one
policy on it: simulate the principal with the action and the resource's tags in the context, or read every
policy it carries. Where a service mints the role, the repository's policy is the declared duplicate of
what the service's text grants, kept because that text moves, and the stage says which door each grant
answers for; in 6h the access role, which carries no AWS policy, is the one principal the repository's
policy alone admits.

**What makes it expensive.** The design was argued on a gate that did not exist, the instrument that reads
the layer (`WH-11`) reads the repository's policy only, and the finding arrived as a by-product of another
measurement.

## Lesson 73 — a selector that takes the last match is a claim that there is one, and the change that adds the second is never read against it

**What happened.** Stage 8, 2026-10-24. `app-etl`'s `test-deploy` followed its run with `get-workflow-run`,
taking the workflow's ARN from the CLI's log with `sed … | tail -1` on *"ARN:"*, written when the manifest
held one workflow. v0.4.0 added `app-etl-train`, created in the same deploy after `app-etl`, so the last
*"ARN:"* line became the train workflow's while the run was app-etl's. The deploy and the run passed; the
job failed 16 minutes in on *"Workflow run not found"*, and the tag `v0.4.0` was spent, since a retry runs
the tag's YAML. The release that added the second workflow was written, linted and unit-tested, and none of
that reads the job's selector.

**Why it is a class rather than a slip.** "The last line", "the first element", `[0]`, `tail -1` and
`head -1` answer correctly for every input their author ran, and the inputs grow through a change made
elsewhere: a manifest's list, an account's resources, a log's verbosity. The change is reviewed against its
own files; the selector lives in a job, a script or a query, often in another repository, and fails only
when it runs, after everything before it passed. Lesson 49 is the same claim held by a comment.

**The rule.** Select by identity, never by position: the name the run line carries, the key an object is
created under, a filter on the attribute that tells the items apart. Where a position is the only handle,
assert the count first and fail naming it. When a change adds a second instance of something (a workflow,
a chain, a bucket, a target), search its consumers for positional selectors over that thing before the
tag.

**What makes it expensive.** It fails at the last step of a long job, after the work it was meant to check
succeeded, on an identifier that names something that exists; on a tag pipeline the fix costs a new tag.

## Lesson 74 — a placeholder that reads correctly after decoding can be inert to a service that substitutes it textually, and the plan that fixes it calls the change whitespace

**What happened.** Stage 10, 2026-10-25. The orchestration module wrote each schedule's target input with
`jsonencode({ chain = …, scheduledTime = "<aws.scheduler.scheduled-time>" })`. `jsonencode` writes `<` and
`>` as `\u003c` and `\u003e`, and EventBridge Scheduler substitutes a context attribute only where the input
carries it literally, so Production's first scheduled executions received the placeholder unsubstituted.
Every reader decoded the JSON first: the HCL, `describe-execution`'s input as a parser reads it, the plan.
The fix's plan rendered the change as `jsonencode( # whitespace changes`.

**Why it is a class rather than a slip.** A service that substitutes placeholders matches bytes: the
Scheduler's `<aws.scheduler.*>` attributes, an EventBridge input transformer's `<path>` names. Every tool
between the author and the service decodes before it shows anything, so an encoder that escapes the
placeholder's delimiters makes it inert while every view reads it as intended. Lesson 56's inert line,
produced by an encoder instead of a missing capability.

**The rule.** Write a value a service substitutes into as a literal template with only the parts that need
encoding encoded (here the chain's key); read back the stored raw string from the service's own API at the
first apply; and read a plan's "whitespace changes" on a JSON string as a byte change.

**What makes it expensive.** It is silent until something consumes the value. No chain forwarded the date, so
the defect cost nothing yet; the first chain that reads it would receive a literal where a timestamp was
expected, at a scheduled run in Production.

## Lesson 75 — a permission the creator holds without a grant moves with whoever creates the object, and a decision that moves the teardown to another identity owes it the grant nobody had to write

**What happened.** Stage 8's decision 27 (2026-10-24) moved Staging's teardown from the pipeline's deploy role
to the user's `make down`. The application slice's table in `app_outputs` is created by the deploy role at
the leg, and Lake Formation gives a table's creator its permissions and nobody else: the account's
administrator, who created the database, holds no `DROP` on a table another principal created in it. The
first such down, 2026-10-25, was refused *"Required Drop on trades_notional"*; the user unblocked it with a
grant by name, which left with the table, and `app_outputs` gained a wildcard grant to the infrastructure
identity. The decision, its plans and its applies were read against IAM, the deploy roles' grants narrowed
and the user's permission set, and the creator's half was written in neither.

**Why it is a class rather than a slip.** Creator-held permissions exist in more than one system here: Lake
Formation's creator permissions on databases and tables, and Redshift's ownership, under which only an
object's owner or a superuser drops it. A decision that changes who creates or who destroys an object changes
who holds that half, and no policy diff shows it, because the permission was never written.

**The rule.** When a decision moves an act (create, alter, destroy) to another identity, list the objects the
act touches and, per object, what its creator holds without a grant; write the new identity's grant in the
same change, and run the act once as the new identity before relying on it.

**What makes it expensive.** It surfaces at the teardown, the step nobody rehearses, after the work succeeded,
and the hand grant that unblocks it leaves with its object and teaches the next release nothing.

## Lesson 76 — a toolchain upgrade on one writer locks out every older reader of the states it writes, and the readers that cannot move on the spot move first

**What happened.** The laptop moved from Terraform 1.15.8 to 1.16.6 on 2026-10-25 (the bump taken 2026-10-22
for CVE-2026-78669), while the deploy image the pipeline's jobs run in carries 1.15.8 until its next release, a
GitLab act. Terraform refuses a state snapshot written by a newer version, *"state snapshot was created by
Terraform vX, which is newer than current vY"*, in a plan, in a `terraform_remote_state` read and in `terraform
output` alike. Every state the pipeline reads or applies was still 1.15.8's that day, because the sitting's
three applies ran before the install; the first laptop apply or `make up` of such a slice after it would have
put the state out of the image's reach: `staging-check` on `staging/egress`, `production-deploy` on
`production/workloads-egress`, and the application and orchestration slices' `terraform_remote_state` reads of
`data/`, `sagemaker/`, `foundation/` and `workloads/` in both targets.

**Why it is a class rather than a slip.** A version is a property of every state a binary writes, not of the
machine alone (Lesson 65's mirror): the laptop and the image are two writers and two readers of the same
states, and upgrading one changes what the other can read without touching a file either of them reads.
Nothing in the plan, the diff or the apply names the second reader; the refusal arrives in a pipeline job,
days later, as the failure of a slice nobody changed.

**The rule.** When two toolchains read the same states, the readers that cannot be upgraded on the spot (an
image, a runner) move first, or every writer that moved stays off the states they share until they do. Here:
the deploy image is rebuilt before any laptop apply or `make up` of a slice the pipeline reads or applies
([`runbooks/promotion.md`](runbooks/promotion.md) §N.1 step 2); the hub and GitLab slices, which no pipeline
reads, are free.

**What makes it expensive.** The lockout is invisible until the pipeline runs, and the way back is a
downgrade of the laptop or an image rebuild in the middle of a release.

## Lesson 77 — a gate that reads a feed gives a dated verdict: the lock that passed on the day it was cut fails on the day it is tagged, and the tag is spent either way

**What happened.** `awsds/dev-env`'s lock was cut on 2026-10-16 and passed `pip-audit` at `default-v0.8.0`'s
release that day. The recipe then changed in one literal, and on 2026-10-25 the same lock met 73 blocking
findings at the gate, in 11 packages, three pipelines (#89 to #91) failing on the tag `default-v0.9.0`, which
the convention spends on first landing: pillow's 41 alone were published against 12.3.0 once 13.0.0 shipped
on 2026-10-16, setuptools' fix 84.1.0 on 2026-10-19. Nine packages moved by a targeted `uv lock
--upgrade-package`; pillow and setuptools could not, their fixed versions forbidden by autogluon 1.6.1's upper
bounds, and entered the accepted list by name (42 entries, `gates-v0.5.0`).

**Why it is a class rather than a slip.** The gate's input is two things, the lock and OSV's records of the
day, and only the first is in the commit. A green pipeline is a reading of the feed at that hour, not a
property of the lock; a tag cut from the same commit days later reads a different feed, and the failure lands
on the one object the project cannot reuse. Lesson 54's three verdicts gain an axis: *when*.

**The rule.** A gate that reads a moving feed is run on the laptop the day of the tag, before the tag, with
the gate's own flags (the dev-env README's *Before a build*); the tag is cut on a green reading, the lock
moved package by package past what moved, and what a dependency's upper bound forbids is accepted by name,
dated and attributed. A bare `--upgrade` is not the move: on 2026-10-25 it resolved an older autogluon and
failed building `configspace`.

## Lesson 78 — a stand-in for a refused call answers what the real call answers to the identity it imitates, read from the path that already works, never from what the first caller tolerates

**What happened.** On 2026-10-26 the CI/CD CLI's `dev` deploy from a space stopped at `ListDomains`, which
DataZone refuses to a project's role (Stage 10 2.1). The command replaced the CLI's lookup,
`get_domain_id_by_name`, with a stand-in whose first answer was `None`, on the premise that the deploy role's
own call in Sandbox returns an empty list, the domain living in Data Governance. The project step, the
lookup's first caller, accepts `None` and goes on; the deploy copied the application's files under the
project's `shared/` and two operator zips under `shared/operatorFiles/`, then stopped in `workflow.create`,
the second caller, which resolves the project's role through the same lookup: *"Domain 'awsds-studio' not
found in region us-west-2"*. The premise was contradicted by a record already in hand: the pipeline's
`test-deploy` creates its workflows through that second caller as the deploy role, so the role's call
returns the domain. The stand-in answering with the manifest's domain id passed both callers, and the deploy
and its run succeeded.

**Why it is a class rather than a slip.** A stand-in replaces a function for every caller, and the caller
that runs first is the one that tests the guess; a tolerant caller passes a wrong answer through, and the
failure arrives at a later caller, after side effects. The guess was about a value nobody read: what the real
call returns to the identity the stand-in imitates. That value was knowable without a call, from a run of the
same code path that had already succeeded.

**The rule.** Before writing a stand-in, list every caller of the function it replaces and read what the real
call returns, to the identity being imitated, from a run that went through all of them; return that. A
stand-in that satisfies only the caller that failed is a second defect, and its first symptom names a later
caller, never the stand-in.

**What makes it expensive.** Each wrong answer costs a deploy and leaves its partial write behind: the copied
files a later deploy syncs over, and operator zips nothing prunes.

## Lesson 79 — a slice applied from an unmerged branch is a revert in every other tree, and its plan reads like a small change of your own

**What happened.** On 2026-10-26 the 6f session applied its pilot to `data-governance/data/` from its PR's
branch: two SMUS Lake Formation seats in `aws_lakeformation_data_lake_settings.this`, and the publisher's
grants. The same evening Stage 9 xxiv's sitting had to plan and apply that slice for the datashare's
association, from a worktree cut from `main` before the PR merged. From `main`'s tree the plan read *1 to
change, 2 to destroy* beside the association: the seats leaving the administrators and the grants destroyed.
The tfvars that tree generates lack `lake_publishing_enabled`, which then defaults to `false`. The sitting
planned from a detached checkout of the pilot's branch, its tfvars regenerated there, read `No changes`, and
applied the association alone. The PR merged during the sitting, after which `main` plans the same.

**Why it is a class rather than a slip.** A slice has one state and every tree has its own code. Once a branch
applies, every tree without its commits describes an older slice, and its plan proposes undoing the newer one
in the words of the change at hand: a `1 to change` on a settings resource reads like drift, a `destroy` of
grants like cleanup, and nothing in the plan names the branch that applied. The rule that sessions hold
slices apart does not cover a cross-stage act, such as xxiv applying the lake's slice. The generated tfvars
add a second way to diverge: two trees whose `backend.py` differ generate different values for one slice.

**The rule.** Before planning a slice another session applied, ask that session, or read its PR, which tree
carries what is applied. Plan from that tree with its tfvars regenerated there, or wait for the merge and
sync. A plan that changes or destroys a resource the change at hand does not touch is stopped, and its author
asked, before anything is applied.

**What makes it expensive.** An apply from the older tree removes another session's applied work without an
error, and that session learns it from its next reading.

**A second instance, 2026-11-22** (Stage 12 2.2, in R1). The tree that applied a slice also holds the inputs
Git does not carry. `production/tooling/` was last applied with
`-var-file=<project folder>/secrets/saml.auto.tfvars`, as `CLAUDE.md` asks. Planned read-only from a worktree
at `main`'s `030a3625` without that file, the slice read *0 to add, 2 to change, 0 to destroy*, where
2026-11-21's plan had read *0 to add, 1 to change*: beside the alarm, `aws_s3_object.gitlab_rb` was to be
updated in place, its SAML block, GitLab's sign-in through Identity Center, leaving the rendered
`gitlab.rb`. With the var-file the plan read *0 to add, 1 to change*, and that plan was applied
(`PutMetricAlarm` at 02:12:56 UTC). The count that grew against the slice's last recorded plan stopped it;
the tree was `main`'s, and nothing in the plan named the missing file.

## Lesson 80 — a revocation that removes a name reads as "not found", never as "denied", and it lands with the last of its asynchronous writes, not with the call

**What happened.** On 2026-11-14 Stage 19's Sandbox sitting revoked `test-experimentation`'s subscription
from the portal at 23:00:00 UTC while a Glue interactive session in that project held the table open
through its resource link. The session's next count, right after the revocation, still answered 10. The
one after it, at 23:01:21, failed with *"[TABLE_OR_VIEW_NOT_FOUND] The table or view
`glue_db_4zojr4rr6bmnww.trades_notional` cannot be found"*. The trails held the fulfilment's removal as two
writes by two other principals: `BatchRevokePermissions` by the producer's project role at 23:00:52 and the
link's `DeleteTable` by the consumer's at 23:01:02 (`SUP-365`).

**Why it is a class rather than a slip.** A grant that reaches a reader through a name, such as a resource
link, a view or a shortcut, is revoked by deleting the name, and every engine that resolves names reports
the name's absence. The API that revokes answers before its writes run, and the writes are another
principal's, so neither the call's answer nor the caller's own trail dates the moment the access ended.
A proof read at the call's answer reports a control that does not work, and an error read later sends its
reader after a dropped table.

**The rule.** Date a revocation from its last write in the trail, read after the trail's delay (Lesson 62),
never from the call's answer. Read a "not found" after a revocation as the revocation until the trail
says otherwise. Where a session could hold the target by its own name, test that path too, since the
deleted name proves nothing about it.

**What makes it expensive.** The negative that passes too early is written down as a broken control, and
the "not found" that follows it is fixed by recreating the name, which a later reader takes for the
access coming back.

**Read again 2026-11-18, from the other side.** A refusal can name a permission when the object is what is
missing. In 6d 2.7 step 5, `throwaway-6d`'s project role was refused `DescribeUserProfile` five times from
21:46:44 UTC, *"no identity-based policy allows"*, on the user's profile in the blueprint's domain.
SageMaker created the profile at 21:47:31, and the same role's same call on the same ARN answered at
21:48:05. The ML policy allows the call only where the profile's `AmazonDataZoneProject` tag equals the
role's, and an object that does not exist has no tag. Under a tag-conditioned allow, read whether the
object existed at that second before reading an `AccessDenied` as a missing grant.

## Lesson 81 — a notebook's engine is a bill of its own, sized by its connection and kept by its idle timeout, and the space's price is not the session's

**What happened.** Stage 19's Sandbox sitting priced its window at the hub's and the endpoints' 0.2 USD/h
and 0.050 USD/h per space. Its Spark read, one `%%pyspark project.spark.fineGrained` cell, opened a Glue 5.0
interactive session of up to 10 `G.1X` workers with a 60-minute idle timeout: up to 4.40 USD/h at
0.44 USD/DPU-h, twenty-two times the rest of the estate. The connection carried that size in its
`sparkGlueProperties`, which no step had read. The session was read at 23:05 UTC and stopped with the
notebook's kernel at 23:07:37, after 1152 s; it would otherwise have run to 00:01. Its `DPUSeconds` read
0.0 at the stop and 3248.6 an hour later, an average of 2.8 DPU under the auto scaling its arguments
carried, and the bill charged that field: 0.9025 DPU-h, 0.3971 USD (`SUP-368`).

**Why it is a class rather than a slip.** A cell runs on an engine its connection names, beside the space
that runs the notebook, and the vendor sizes that engine. The idle timeout ends the session an hour after the
last cell, not at it. A cost line written from the space's instance type and the slices `make status` reads
leaves out every engine a cell starts, because neither the instance nor the slices hold it.

**The rule.** Before a cell runs on a project connection, read the connection's size (`get-connection`,
the engine's properties) and put the engine in the sitting's cost line. When the reading is done, close the
kernel and read the engine's session `STOPPED` (`glue get-session`), before the space is stopped. Read its
consumption from `DPUSeconds` once the field is filled, never at the stop.

**What makes it expensive.** The engine bills while the person reads the result. At the connection's
ceiling one forgotten hour costs what 22 hours of the sitting's hub and endpoints cost, 4.40 against
0.2006 USD/h; at the measured session's average, 1.24 USD/h, it costs six.

## Lesson 82 — a refusal diagnosed as a shape and granted as a list stays open for every member the list left out

**What happened.** `SUP-267` diagnosed the blueprint's refusal of a workflow's first job by its mechanism:
the operator reads the job name before it creates the job, and AWS's project-role policy scopes that read
to the caller's project tag, which a free name cannot carry. The grant written from it (`sandbox/workflows/`,
2026-10-16, and `<env>/studio/workflows.tf` from Stage 18) named the members that had failed,
`DescribeProcessingJob` and `glue:GetJob`. `SUP-268` recorded on 2026-10-20 that `SageMakerTrainingOperator`
calls `DescribeTrainingJob` the same way, while training still ran under the application role. Stage 19's
decision 6 (b) moved every workflow onto the deployment project's role, and `app-etl-train` first ran under
a project role in `v0.5.1`'s `staging-test` (2026-11-16), where `DescribeTrainingJob` was refused past the
gate. The fix was the same pair on `training-job/*`, two applies and a new tag.

**Why it is a class rather than a slip.** A diagnosis names a mechanism and a grant names actions. The run
that fails supplies the actions, so the members that have not run yet are missing from the list while the
mechanism still covers them. Each fails at its own first run under the identity, and the last to run is
the task the promotion runs, often the least frequent one. The mechanism is written in the supplement and
the grant in a slice, so a decision that moves a task is read against neither. Lesson 75 is the sibling
for what a creator holds without a grant.

**The rule.** When a grant answers a diagnosed mechanism, list the mechanism's members across what the
estate runs (the operators the templates and the workflows name) and grant each one, scoped as the measured
one. When a decision moves workloads onto an identity, run each of their tasks once under it before the
tag, in the dev project, where a refusal costs nothing.

**What makes it expensive.** The refusal arrives in the tag's pipeline, past the gate, where neither the
grant nor the template of the running tag can change; here it cost an hour, two applies and `v0.5.2`.
Sandbox's grant carries no training pair, so by the same reading a training task in a Sandbox project
would be refused the same way; none has run there.

## Lesson 83 — a retry reuses every name the first attempt spent, and a job whose objects are named after the pipeline has no retry

**What happened.** `app-etl`'s `staging-test` named each chain's execution
`$CI_COMMIT_TAG-$CI_PIPELINE_ID-<chain>`. In `v0.5.1`'s pipeline #126 the `app-etl` execution succeeded and
`app-etl-train` failed on a grant (Lesson 82). The grant was fixed outside the template, so the same YAML
would have run correctly on a retry, and the retry would still have been refused at its first call: GitLab's
retry keeps `CI_PIPELINE_ID` and changes `CI_JOB_ID`, and Step Functions answers a closed execution's name
with `400 ExecutionAlreadyExists` for 90 days (the `StartExecution` reference, read 2026-11-16). Naming the
executions after the job was a template change, and a tag never moves, so a failure fixed outside the
template still cost `v0.5.2` and a full pipeline. The same night `staging-deploy`'s retry passed (job 796),
because the CI/CD CLI updates its workflows in place.

**Why it is a class rather than a slip.** A retry is a pipeline's recovery path for a job past its gate, and
every name a job derives from the pipeline or the tag is the same on the retry. A service that keeps a name
after its object ends refuses the second attempt, whatever the first one's outcome. The author runs the job
once, and a first run never exercises its retry.

**The rule.** A job that creates a named object outside GitLab names it after the attempt (`$CI_JOB_ID`, or
a time stamp, as the training job's name does), or adopts the object its name already holds. Before a tag,
read each job's external names with the question "what does the second attempt send?".

**What makes it expensive.** A failure fixed outside the template (a grant, a quota, a transient refusal)
costs one click on a job that can be retried. On a job that cannot, it costs a new tag, a merge request, a
build and the gates again.

## Lesson 84 — the laptop's shell is zsh, and a command written as bash expands to another string before it runs

**What happened.** The commands of this project run in zsh: the Bash tool's shell and the user's terminal.
Four bash habits read differently there, each met in Stage 19's sittings:

- `"$M:examples/app-etl"` applied zsh's `:e` modifier, and `git ls-tree` received `xamples/app-etl`
  (2026-11-16);
- an unquoted `$s` was not split into words, so `set -- $s` set one argument (2026-11-15), and `aws … $P`
  received `--region us-west-2 --profile …` as one word and answered *"Unknown options"* (Stage 6e,
  2026-11-22);
- `echo ======` failed with *"===== not found"*, since `=word` expands to the path of the command `word`
  (2026-11-16);
- a glob that matched nothing refused the whole line: `terraform-modules/sagemaker-app*` (2026-11-16), and
  on 2026-11-08 behind `2>/dev/null`, where the refusal read as an empty result and a false absence went
  into three files (Lesson 62's third instance).

The Bash tool's `grep` is a shell function that runs ugrep 7.8.4. On 2026-11-16 it refused
`(verification |\b)xxvi\b` with *"empty (sub)expression"* and exit 2, and inside `$(…)` behind
`2>/dev/null` the count read empty, the same silence from another cause. On 2026-11-22 it refused two
bounded repeats, `[^"]{0,40}` and `[^"]{0,80}`, in one pattern over a session transcript with *"exceeds
complexity limits"* (Stage 6e). A search whose absence is evidence runs as `grep -F` or in Python, with its
exit code read.

Both recurred on 2026-11-22, in Stage 6g's trail reads. An unquoted `$ids` reached
`batch-get-query-execution` as one argument, refused with *"Member must satisfy regular expression pattern:
\S+"*, a message about the parameter's shape that never names the shell. Ugrep refused
`.{0,80}6g 2\.4.{0,90}` with *"exceeds complexity limits"* and exit 2.

**Why it is a class rather than a slip.** The differences are in expansion, which happens before the
command runs, so the command receives another string and nothing reports the substitution. A modifier such
as `:h` or `:t` yields a valid path, and a destructive command runs on it. The runbooks' fenced `bash`
blocks and the habits that write them are bash; the shell is not.

**The rule.** In a command for this laptop: brace every parameter a colon follows (`${M}:path`), quote a
glob a tool expands itself (`--include='*.md'`), split a list explicitly (`${=s}` or an array), and quote a
word that begins with `=`. A script carries its interpreter in its shebang and is never pasted into the
shell.

**What makes it expensive.** The failure is silent wherever an error is redirected, and a wrong string that
is still a valid argument makes the command succeed on something else.

## Lesson 85 — a name has a composer, and a record that infers it from the name's shape credits the default

**What happened.** Two names were credited to the wrong party, and both were found on 2026-11-16.

- `SUP-254`, from a reading of 2026-10-20 in Staging, took the workflow log group
  `/aws/mwaa-serverless/<domain>-<project>/<workflow>` for MWAA Serverless's default and recorded that the
  CI/CD CLI passes no `LogGroupName`. The CLI composes the name (`build_idc_log_group_name`) and passes it
  in `CreateWorkflow` and `UpdateWorkflow`, as its code shows. Stage 19 decision 27 was first drafted on the
  wrong premise.
- Stage 19 act 7 granted the load's database role to `IAMR:<the project role's name>`, the spelling Redshift
  documents for an IAM role. The project role carries `RedshiftDbUser = user-project@<project id>`, which
  DataZone writes, and the Glue job connected as `IAMR:user-project@<project id>` (`SUP-205`); verification
  xxxii's first run failed on *"permission denied for schema trades"*.

**Why it is a class.** A name with a recognisable shape looks like the platform's default, and the default
is the one hypothesis that needs nothing configured to be true. Something else composed both names, a
client in one and a tag in the other, and neither shows in the object.

**The rule.** Before a record says who names an object, read the request that created it: the trail's
`requestParameters` or the client's code for a resource, the role's and the session's tags for a database
user. Where neither can be read, the record says the composer is unread.

**What makes it expensive.** A wrong composer moves the fix to the wrong place: a retention rule aimed at the
service instead of the client's parameter, a grant to a user no session reaches.

## Lesson 86 — a reply that reports an act names the act, never its object, and the object is read before the step that consumes it

**What happened.** On 2026-11-18 the session asked whether to make Stage 20 decision 17 (b)'s change in
`app-dbt` after the merge of `awsds-workflows` pull request #28, and the user answered *"Fiz o merge. Pode
fazer a mudança."* The merge the user had made was this repository's PR #319, at 15:33:19 UTC; #28 was still
open, and that repository's `main` still at `1a50ceb`. The change's pin is #28's merge commit, which did not
exist yet. The session read both pull requests' states before it wrote the pin, wrote the rest of the change
on a branch cut from the merge it found, and left the pin for #28's merge (Stage 20's log, the same day).

**Why it is a class.** Two pull requests were open at once, one per repository, and the question named one of
them. The answer reports the act the user had just performed, and the act is real; its object is whichever
the user had in front of them. A confirmation carries no identifier, so it fits every object of the right
kind.

**The rule.** A step that consumes another party's act reads the act's object first: the pull request's state
and merge commit, the slice's state, the project's membership. A "done" in the chat authorizes the step and
never supplies the identifier it consumes (Lesson 38).

**What makes it expensive.** A pin taken from `main` before the merge names the commit the change was meant to
leave, and the lint refuses it at the application's first push, weeks later and in another system.

## Lesson 87 — a gate written against the first application's shape fails on the next one's edge, and the failure reads as the application's

**What happened.** The gates' pip-audit step was written for `app-etl`, whose runtime export pins every
package for one platform. On 2026-11-17 `app-genai`, which has no runtime package, met
`set -eu; pinned="$(grep -c == req)"`: `grep -c` prints 0 and exits 1 on a count of zero, so the step fails
on an empty export, and the application's first release waits on a gates tag (Stage 17's log, 10.6). On
2026-11-18 `app-dbt`'s lock met the same count from the other side: pip-audit 2.10.1 skips a pin whose
marker its runner does not match, and the job fails when it audits fewer packages than the export pins, so
the lock was cut for Linux and macOS alone, 80 pins to 78 (Stage 20's log).

**Why it is a class.** A shared gate encodes the shape of the first thing it ran on: a list that is never
empty, a lock for one platform, a name that always matches. Lesson 31's check keeps passing while the design
spreads; this one fails, and the failure names the new application, so it reads as the application's defect
rather than the gate's assumption.

**The rule.** Before a second application rides a shared gate, run the gate on that application's shape with
nothing up, its empty and multi-platform cases included, and write each edge into the gate's own tests. A
count that may be zero is read where its exit status does not decide the step (`grep -c … || true`, or the
count taken in the language that reads it).

**What makes it expensive.** The gates ship as a tagged image, so the fix is a new tag and a pin moved in every
application that uses it; bending the application to the gate, as `app-dbt`'s lock was, hides the
assumption from the next one.

**Read again 2026-11-23** (R2, the logs of Stages 8 and 20), three times on one day. `app-dbt`'s
`build-task-code` checked that `run-dbt.sh` packs at mode `0755`, which every build on the laptop met under umask
022; the runner's docker executor checks the file out at `0777`, so `v0.1.0`'s pipeline stopped and the tag was
spent. After the releases, `./aws/orchestration.py`'s `OR-8` refused `app-ml`'s registration by the project role,
the design of Stage 17's pass 9, because the check reads `app-etl`'s retired shape, where the deploy role
registered; and `./aws/deploytargets.py`'s `DT-8` refused `app-dbt`'s own `app_dbt.trades` in Staging for sharing a
lake table's name. A check on a file's mode is run where the file is checked out, and an instrument that names
one application's objects is read against the next before its release.

## Lesson 88 — a key handed to a platform is handed to every service it creates through, and each brings a key contract the platform's page does not list

**What happened.** The project key reaches SMUS once, as the Tooling configuration's `KmsKeyArn`, and its
policy was written to SMUS's key-permissions page (Stage 6 step 2.1). On 2026-11-22 the Bedrock IDE created
two components under it, and each was refused on a contract that page does not name. The knowledge base's
vector bucket was admitted and its index refused until the key let `indexing.s3vectors.amazonaws.com`
decrypt (`SUP-410`, `sagemaker-prereqs-v0.13.0`). The guardrail was refused until the provisioning role could
`kms:CreateGrant` on the key (`SUP-417`, v0.14.0). S3 Vectors' encryption page and Bedrock's guardrail
encryption page each state its statement, and neither was read before its component's first create. The
estate paid one rung at a time: two refusals, two tags, two applies and two failed components to delete
(Stage 17's log).

**Why it is a class.** A platform that provisions through other services passes its key down, and each
downstream service uses the key with its own principals and operations: a service principal that decrypts
asynchronously, a grant the creating role must be allowed to make. The platform documents its own use of the
key, so a policy written to its page is complete for the platform and incomplete for every service beneath
it. Lesson 17's service creates principals nobody chose; here the principals are documented, on pages the
platform does not link. Lesson 82's grants are written from the refusals that ran and stay open for the
members not yet run, and these refusals arrived the same way, one first run at a time. This lesson names
what to read in advance: the key contract of each service the platform creates through.

**The rule.** Before the first create of a platform component that encrypts, list the services it provisions
through (the component's stack, its blueprint's template or its first trail) and read each one's key page.
Every statement they state goes into the key's policy in one change, on the component's switch (Lesson 14).
A refusal naming KMS on a component's create is read as a missing downstream contract before it is read as
a missing platform permission.

**What makes it expensive.** The key's policy lives in a tagged module, so each missing statement costs a
tag, a pin and an apply. A failed component leaves a blueprint deployment and a definition, deleted in two
portal acts before the component can be created again (`SUP-410`'s later reading). Staging and Production
pin older tags, so a statement found in Sandbox reaches them only at their next apply.

## Lesson 89 — a grant conditioned on a session's context reaches only the engines that pass the context, and a refused read through another engine leaves a success in the trail

**What happened.** On 2026-11-22 (Stage 19's pass 5) the warehouse read Production's
`app_etl.trades_notional` through `eighth-experimentation`'s subscription. The subscription's grant is
DataZone's: `SELECT` to Sandbox's `IAMPrincipals` under `context.datazone.projectId`, and the project's
Athena read through the same link was vended the same day (`SUP-416`). Redshift read `awsdatacatalog` as the
project's access role with no DataZone context (`querySessionContext.additionalContext` `{}`), and query
14915487 was refused in 340 ms: *"Insufficient Lake Formation permission(s) on trades_notional"*. The trails
held three `BatchGetTable` with no `errorCode` and no `GetDataAccess`. `DESCRIBE` and `SELECT` named to the
access role admitted the next read, query 14915502 (`SUP-461`).

**Why it is a class.** To Lake Formation a principal is a role plus the context its session carries, and
each engine builds the session its own way: the portal's Athena passes DataZone's project context, and
Redshift's mounted catalog passes a role alone. A grant written under a context is a grant to the engines
that pass it, whatever role they run as. Lesson 28 makes reach an intersection of grants, and the engine is
one more term of it. The refusal does not read as one in the trail either: the catalog calls answer and the
vend never happens, so the only refusal is the engine's error text, and Lesson 62's absence takes the shape
of a success.

**The rule.** Before an engine reads a governed table, name the principal and the context that engine
presents, and read the first read's `GetDataAccess` in the trail, or its absence. A read that works in one
engine and is refused in another, for the same project, is a context difference before it is a missing
grant. A grant named to the principal a context-less engine presents is scoped to the table and recorded
with its revocation.

**What makes it expensive.** The subscription reads `COMPLETED` and the project's Athena reads work, so the
refusal is taken for a Redshift permission, and an instrument that counts error codes reports a clean read.
A named grant lives outside DataZone's lifecycle: revoking the subscription leaves it standing until it is
revoked by hand (Stage 19's step 7).

## Lesson 90 — a working copy reaches a run through two commands, `run` carrying its variables and `deploy` its files, and an edit is live only once its own command has run

**What happened.** On 2026-11-22, Stage 17's day 3, `app-genai`'s reading 2 changed one filter of its guardrail
definition, deployed it and ran the triage, which published version 2. The change was then discarded in the
space's working copy, as step 10.4 says, and not deployed. The triage under the deny, an hour later, logged
*"unchanged, version 2, definition sha256 ed309c78…"*: the discarded definition was still the project's. In the
same hour two edits made with no deploy reached the next run: `EXPECT_UNGUARDED` set to `refused` in the
manifest, which the probe read, and `TRAINING_IMAGE_URI` corrected in the sourced `.env`, which the next
training job ran on (`SUP-282`'s later reading). The day's records note the difference (Stage 17's log).

**Why it is a class.** The CI/CD CLI's `run` reads the manifest when it starts a run and passes the stage's
variables as the run's parameters. The workers run the archives and the definitions the last `deploy` wrote.
So one working copy is two snapshots to a run: its variables are live at the next `run`, and its files only
after a `deploy`. A discard is an edit like any other, and a file restored in the working copy stays changed in
the project until it is deployed again. Nothing in a passing run says which snapshot it read: the repository's
merge request carries the restored file while the project serves the discarded one.

**The rule.** After an edit in a working copy, name the command that carries it to a run. A manifest variable,
or a shell variable the manifest names, travels with `run`. A file under an item `deploy` copies (code,
definitions, samples) travels with `deploy`, and so does its discard. A reading that depends on an edit says
which deploy it followed, and a sitting ends with the project holding the working copy's files, or with the
difference recorded beside what it leaves standing.

**What makes it expensive.** A guardrail's versions only accumulate. The task publishes a version whenever the
definition's hash differs from the latest's, so restoring the original publishes a third version equal to the
first rather than returning to it. A reading run against the wrong definition is silently wrong: the
accuracy here came out the same, but a filter that blocks would have changed the planted rows' outcomes and
been credited to the deny.

## What AWS does that its documentation does not say

The lessons above are habits. The facts about the platform that cost a measurement to learn are in
[`docs/AWS_SUPPLEMENT.md`](../AWS_SUPPLEMENT.md): one `SUP-nnn` entry per behaviour of an AWS service, of
Terraform or of a tool run against the estate, by service. The stage logs and the stage files name that
list as `lessons.md`'s second list, its platform list or the lessons' AWS list.

---

*Plan core: [GENERAL_PLAN.md](../GENERAL_PLAN.md) · Decisions: [docs/plan/decisions/INDEX.md](decisions/INDEX.md) · Stages: [docs/plan/stages/INDEX.md](stages/INDEX.md)*
