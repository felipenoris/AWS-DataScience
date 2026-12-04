# Log — Stage 6 — SageMaker Unified Studio

*Manual actions performed in AWS, by hand. Written cooperatively by the user and Claude
([`INDEX.md`](INDEX.md) carries the writing and provenance rules). **An entry carrying no provenance
note of its own is the user's.**
Stage: [`docs/plan/stages/stage-06a-unified-studio.md`](../plan/stages/stage-06a-unified-studio.md).*

*Provenance is named by subject rather than by ordinal, the convention
[Stage 3's log](log-stage-03-networking.md) adopted. Identifiers are redacted as
`scripts/check-identifiers.py` requires, with the substitutions declared once per entry.*

*File initialized 2026-08-19 on the user's request, before the stage opened: three of its five
execute-time decisions (3, 4 and 5) were settled before it, and the stage file says those decisions are
recorded here (Lesson 16). The first three entries are doc-and-decision sittings; only the third touched
AWS, and only to read.*

---

## 2026-08-19 — Decision 3 closed before the stage, and the PrivateLink release read against it

*Provenance: **this entry is Claude's**, written on the user's request in the same sitting. **No AWS call
of any kind was made — not a write, not a read.** Every source below is AWS *documentation*, fetched from
the public web and cited in [`docs/REFERENCES.md`](../REFERENCES.md); everything else is repository edits.
Where this entry says "measured", it means measured against a document, never against the account — the
distinction matters more here than in any earlier stage log, because a documentation reading is exactly the
kind of evidence that ages.*

Nothing was built, applied, attached or probed. Stage 5 was mid-flight in a parallel session; this sitting
touched none of its files.

### Which Stage 6 decisions could be pulled forward

The user asked whether any decision blocks Stages 5 and 6, and which of Stage 6's could be settled early.
Both stage files answer the first with *"Blocking questions for the user: none"*; the second came out as
three of the five:

| Decision | Verdict on pulling it forward |
|---|---|
| 3 — the Athena Spark disable set | Yes, with a concrete gain: Stage 5 step 4.3 already owes a phase-4b amendment, so both could share one battery sitting |
| 1 — the Spark runtime | Yes: prices already measured, and the answer feeds the endpoint lists Claude authors |
| 5 — the blueprints left off | Yes: no measurement in it, a restatement of D7/D28 and Lesson 6 |
| 2 — TIP | No: its input is Stage 5's verification (viii) map, authored in that stage's pass 2 |
| 4 — the Lakehouse blueprint | No gain: a minimal default, one resource to add later |

The user took decision 3 first and asked for its context before deciding, which turned the sitting into a
documentation pass.

### The network-isolation page re-read

Claude re-read AWS's *Network isolation in SageMaker Unified Studio* page in full rather than the summary
the plan had carried since 2026-08-16. The plan's characterisation held: the SCP is the only one of the
three documented controls that is preventive and spares Athena SQL. Four details were sharper than
recorded and are now in the stage file:

1. AWS ships the statement itself: `Sid` `DenyAthenaSparkStartSession`, actions
   `athena:StartSession` + `athena:UpdateSession`, `Resource` `arn:aws:athena:*:*:workgroup/*`, with the
   page permitting a narrower Region/account/workgroup scope.
2. AWS's wording for the Tooling blueprint's Athena flag is that it prevents Athena SQL *and* Athena Spark
   from being provisioned in new projects, so it is also not retroactive: two reasons to leave it on,
   where the plan had one.
3. The third documented control is not the permissions boundary the plan assumed. It is *"remove
   Amazon Athena Spark permissions from individual project IAM policies"*, a grant-shaped edit on
   blueprint-authored policies (Lesson 11, INT-15). Step 2.1's boundary is a deny-shaped ceiling from a
   slice this repository owns: stronger than the documentation, and therefore a deviation to record
   rather than a copy to claim.
4. `DenyUserAccessFromUnauthorizedVPCs` carries three conditions, not two. The missing one is
   `StringLike aws:userid = *:user-*`, which confines the deny to portal users and spares the catalog
   service running on the same role. The on-behalf carve-out INT-16's fallback (i) wanted proven is
   already in AWS's shape, through the `userid` form rather than `aws:ViaAWSService` alone. Propagated to
   [`integrations.md`](../plan/integrations.md)'s INT-16 row.

Two findings belong to other decisions and are recorded where they land: the required-endpoint table is
materially longer than the four-name sample the plan carried, and pairs `q` with a `us-east-1`-only
`codewhisperer` endpoint that a `us-west-2` VPC cannot reach through an interface endpoint (step 4.2);
and the optional table asks four endpoints for EMR Serverless against one for Glue interactive sessions.
The second reopened decision 1: the recommendation had compared compute and never saw an idle line of
order USD 0.12/h running 24×7.

### The 2026-04 PrivateLink release, raised by the user

The user produced [the announcement of 2026-04-21](https://aws.amazon.com/about-aws/whats-new/2026/04/amazon-athena-spark-aws-privatelink/),
*Amazon Athena Spark adds support for AWS PrivateLink*, and asked whether it had already solved the
problem. It had not:

- The release moves the client → session path: Spark Connect (gRPC submission), the Live UI and the
  Spark History Server, reachable through three new interface endpoints on Spark 3.5 workgroups.
- It does not move where the session runs. There is no `NetworkConfiguration`, no subnet and no security
  group, anywhere in the Athena Spark API. Confirmed twice: the *considerations and limitations* page
  mentions VPC at no release version, and the SMUS network-isolation page, current after the release,
  still answers VPC connectivity with *"use Amazon EMR or AWS Glue instead"*.
- The executor stays outside the VPC, which is open question 12: outside the endpoint policies, the flow
  logs and every `aws:SourceVpce` condition.

Two details on the feature's page argue for the deny, both new to the plan: VPC endpoint policies are not
supported on the three session endpoints (the documented workaround polices
`GetSessionEndpoint`/`GetResourceDashboard` on the Athena API endpoint instead, in allow shape), and a
session URL minted inside the VPC is reachable from the public internet by design, carrying plans, schema
and stage detail and persisting in the History Server.

### Whether declining the Spark session endpoints reaches Athena SQL

The user's remaining doubt was whether declining the three `athena.*` session endpoints could damage
Athena SQL, which D13 depends on. It cannot: the SQL path rides `com.amazonaws.<region>.athena`, the API
endpoint, which the same page lists as required and which this design creates; the three declined ones
are Spark session surfaces. One shared edge: `GetSessionEndpoint` and `GetResourceDashboard`, the calls
that mint session URLs, travel over that same required `athena` API endpoint, the only Athena endpoint
that accepts a VPC endpoint policy.

### Decision 3 — taken in full, 2026-08-19, by the user

The re-read closed two of the three questions Claude had posed: the Tooling flag stays on and the SCP is
the mechanism; the `Resource` stays at AWS's wildcard because narrowing it to `us-west-2` would *permit*
Spark elsewhere. The user took the three remaining points in order:

1. Timing: not pulled forward. The amendment and its probes stay at step 1.6, run when the stage opens.
   Sharing Stage 5's phase-4b sitting did not outweigh inheriting 4.3's scheduling constraint, and there
   is no surface to protect until this stage builds one.
2. The boundary gets no Athena Spark clause (the recommendation adopted). An OU SCP reaches every IAM
   principal in the member accounts, project roles included; the only exemption is service-linked roles,
   and no SLR opens a Spark session. The clause would deny nothing the SCP does not, and only one of two
   policies denying one call is ever proven (Lesson 20). Revision trigger: the first principal an OU SCP
   does not reach.
3. The endpoint abstention is written (the recommendation adopted, after the SQL question was settled): a
   commented exclusion beside `extra_services` in `sandbox/egress/main.tf` and
   `development/egress/main.tf`, plus step 4.1's instruction to keep the Spark session domains off the
   DNS Firewall allow-list, where default-deny already excludes them (Lesson 5; `terraform fmt -check`
   clean on both).

The revision trigger for the deny itself: Athena Spark gaining an equivalent of `NetworkConfiguration`,
executors in our subnets under our security group. Not "Athena Spark supports VPC", which the April
headline already says about the control path. It travels into `POLICIES.md` with the statement.

### What this sitting owes the stage

- `POLICIES.md` has no row yet: no policy changed. The row is written at 1.6 with the statement, and step
  1.6 carries the three things it must say: the deviation from the documented third control, why the
  `Resource` stays a wildcard, and the revision trigger.
- The probes are 1.6's: the positive (`athena:StartSession` denied naming the policy, from a persona
  session in Development or Sandbox) and the negative (`athena:StartQueryExecution` still succeeding in
  the same account, or the amendment took D13 with it).
- Decision 1 is reopened, to be settled with the endpoint-count number in hand.

### Files touched in this sitting

[`docs/REFERENCES.md`](../REFERENCES.md) (the network-isolation entry corrected; a new entry for the
PrivateLink release with its two documentation pages, written as *why it does not retire decision 3*),
[`stage-06a-unified-studio.md`](../plan/stages/stage-06a-unified-studio.md) (steps 1.6, 1.7, 4.1, 4.2,
decisions 1 and 3, the Status row), [`open-questions.md`](../plan/open-questions.md) item 12,
[`integrations.md`](../plan/integrations.md) INT-16, both Interactive `egress/main.tf` files, `CLAUDE.md`,
and this file. `make check` green throughout; `make check-docs` red only on its pre-existing pre-Stage-2
prose and the `CLAUDE.md` size budget. Nothing committed by Claude.

---

## 2026-08-19 — Decisions 4 and 5 closed before the stage: the blueprint allow-list

*Provenance: **this entry is Claude's**, written on the user's request in the same sitting. **The
decisions are the user's**, taken in chat over context Claude assembled; **no AWS call of any kind was
made — not a write, not a read.** The one piece of evidence is a fresh fetch of the *Supported
blueprints* admin-guide page ([`docs/REFERENCES.md`](../REFERENCES.md) carries the annotated entry);
everything else is repository edits. The same ageing caveat as the previous entry applies: measured here
means measured against a document.*

Nothing was built, applied, attached or probed.

### The *Supported blueprints* page re-read

Preparing decision 5's context, the *Supported blueprints* page was re-read for its per-blueprint
**Resources created** column, which the 2026-08-16 pass had used only for the names. Two facts came out
of that column; the first is a correction.

### Decision 4: `DataLake`, not `LakehouseCatalog`

The page says `LakehouseCatalog` *"provisions a new catalog in the Amazon SageMaker Lakehouse that is
backed by Amazon Redshift Managed Storage"*; the Glue/Athena project surface (Glue databases, Lake
Formation permissions, an Athena workgroup, the shape that lands on Stage 5's substrate) is
`LakeHouseDatabase`, API name `DataLake`. The plan had the two inverted: D26 wrote "Lakehouse Catalog in
its Glue/Athena form" and decision 4's recommendation was to start with `LakehouseCatalog` alone
(Lesson 16; nobody had read the second column until the user asked what the difference between the two
was).

Decision 4, the user's: `DataLake` alone; `LakehouseCatalog` is disabled, filed in decision 5's category
3 beside its storage sibling `RedshiftServerless`, whose D12 argument (a second, larger query bill on top
of Athena's) reaches it.

The second fact: the `Workflows` blueprint *provides the CloudFormation template* for the MWAA
environment; the fee-bearing environment is born when a project first uses the blueprint, not when it is
enabled.

### Decision 5, the user's: the blueprint categories

Taken as an allow-list, not a deny-list: the recommendation had named three exclusions and left
`EMRonEC2`, `PartnerApps` and `Quicksight` owned by nobody. The user's distribution:

- Category 1, enabled by default (the step 1.4 map, and `US-3`'s allow-list): `Tooling`, `DataLake`,
  `EMRServerless` (following reopened decision 1's outcome) and `AmazonBedrockGenerativeAI`, all
  per-use. Bedrock's `PRICING.md` row is owed before the 1.4 apply (Lesson 6), and its runtime endpoints
  join 4.2's measurement.
- Category 2, on demand: authorized, outside the map until a named trigger fires, then commit + apply
  (price measured at that moment where the table lacks one). `Workflows` OnDemand; trigger: D28's
  last-rung fallback, INT-14's chain falling through at Stage 10, and then `[E]`. `MLExperiments`;
  trigger: experiment tracking concretely needed, the MLflow tracking server being a standing resource
  with no idle shutdown.
- Category 3, disabled: enabling amends decision 5, price first. `EMRonEC2`, `PartnerApps`,
  `Quicksight`, and `LakehouseCatalog` per decision 4. `RedshiftServerless` stays a never: enabling it
  reopens D26/D12, not this decision.

The mechanism, stated in [`docs/SMUS.md`](../SMUS.md) (created this sitting as the descriptive
reference, with a `CLAUDE.md` routing row): the `US-3` allow-list holds category 1; a category-2
blueprint joins the constant in the same commit that adds it to the step 1.4 map (Lesson 14). No
preventive form exists, since no IAM condition key names which blueprint a call enables, so enforcement
is authoring plus the reading (Lesson 22), on top of the 1c fence around who can call `datazone` at all.

### Files touched in this sitting

[`stage-06a-unified-studio.md`](../plan/stages/stage-06a-unified-studio.md) (step 1.4's enabled set
rewritten against the categories; decision rows 4 and 5), [`docs/SMUS.md`](../SMUS.md) (created, then
corrected for the inversion), [`aws/studio.py`](../../aws/studio.py) (`US-3` tightened from
Redshift-absence to the category-1 allow-list, `AmazonBedrock*` prefix rule for the seven
sub-blueprints; `ruff` clean), [`docs/REFERENCES.md`](../REFERENCES.md) (the *Supported blueprints*
entry annotated with the re-read), `CLAUDE.md` (the routing row and the position bullet), this file,
and [`INDEX.md`](INDEX.md). `./scripts/check-identifiers.py` OK. Nothing committed by Claude.

---

## 2026-08-19 — Decision 1's reopening re-read: the endpoint cost corrected, and the fine-grained access control axis

*Provenance: **this entry is Claude's**, written on the user's request in the same sitting. **Unlike the
two entries above, this sitting did make AWS calls — two, and both are reads**: `sts get-caller-identity`
(the check the rules require before any `aws` command) and `ec2 describe-vpc-endpoint-services` in
`us-west-2`, as the **infrastructure user** on **Sandbox** through `InfrastructureAccess`. **Nothing was
created, changed, attached or probed**, and no Terraform ran. Everything else is AWS documentation fetched
from the public web — cited in [`docs/REFERENCES.md`](../REFERENCES.md) — plus repository edits. The
ageing caveat of the two entries above still applies to the documentary half; the one paragraph below
marked *measured against the account* does not carry it.*

### The framing re-checked

The user had closed decisions 3, 4 and 5 in a parallel session and asked Claude to re-read the repository
and say whether its earlier framing still held. It did not, in one place: decision 1's reopening is right
that the compute comparison missed a cost, and wrong about how much, because it priced the endpoints at
AWS's recommendation instead of at this project's applied rule.

### The endpoint services, measured against the account

`aws ec2 describe-vpc-endpoint-services`, filtered on `emr`/`glue`/`datazone`, returns in `us-west-2`:
`emr-serverless`, `emr-serverless-services.livy`, `emr-serverless-services.sessions`,
`emr-serverless.dashboard` and `emr-dashboard`; `glue`, `glue.sessions`, `glue-fips`, `glue.dashboard`,
`glue-studio-sparkui-service`; `datazone` and `datazone-fips`. This establishes that the names in the
admin guide's optional table are real service names in this Region, so neither side of decision 1 rests
on a documentation artifact, and that `glue.sessions` is a second endpoint beside the `glue` the required
list already carries. It does not establish which of them a session needs: no API answers that, which is
why step 4.2's rule is *measure from the flow logs, do not copy the table*, and why it is one of the two
readings this decision now ends in.

### The correction

1. It priced two AZs. Two is AWS's high-availability recommendation on the network-isolation page, and
   Stage 3 step 8.5 declined it in writing (D9: *"two AZs doubles the largest hourly line item, and a
   resource in the other AZ still resolves and reaches it"*); the 33 interface endpoints of that stage
   were applied, measured and torn down single-AZ. Under the rule this project applies, the delta is
   three endpoints × USD 0.010/h × two Interactive accounts ≈ USD 0.06/h, half of the row's figure.
2. It called the line 24×7. The interface endpoints live in `egress/`, which is `[E]`: under the D11
   discipline they exist only while the slices are up, and `make down` takes them to zero, as Stage 3
   measured (USD 0.0000/h after teardown). The always-on reading is a teardown-discipline failure, not a
   rate; it is kept as a named risk because the failure has a precedent (Stage 4 left its host
   `running`) and D12's budget notifies nobody.

### The standing tail on the compute side

The original recommendation weighed only per-use compute metering and missed a standing line. The
reopening weighed only the standing endpoint line and missed that the compute side has a standing tail of
its own, documented:

- A started EMR Serverless interactive application maintains one pre-initialized kernel worker of
  4 vCPU/16 GB, *"even if you don't specify any pre-initialized capacity for drivers"*, ≈ USD 0.30/h at
  the x86 rate. It is bounded by `autoStopConfig` at 30 minutes of application idle, but the kernel idle
  timeout is 60 minutes and cannot be modified. The SMUS Spark Connect path adds a pre-initialized
  1 driver + 3 executors, released after 15 minutes idle.
- Glue's floor is not the 1-DPU minimum the recommendation cited: *"An Interactive Session has 5 DPU by
  default"*, ≈ USD 2.20/h while a session is open, at the measured 0.44/DPU-h.

Each reading corrected its predecessor's blind spot and introduced one of its own, which is why decision 1
now ends in readings rather than in a number.

### Fine-grained access control on the notebook Spark path

Preparing the context turned up an axis that outranks both cost readings and had appeared in neither:

- On the notebook's Spark Connect path, the SMUS user guide states the same limitation for all three
  engines, AWS Glue, EMR Serverless and EMR on EC2: *"Fine-grained access control (FGAC) is not
  supported. Only full-table access is available"*, with trusted identity propagation unsupported beside
  it. EMR Serverless on that path is documented as compatibility mode only.
- At the compute-connection level the two permission modes are `project.spark.compatibility` and
  `project.spark.fineGrained`. The EMR Serverless *Add compute* dialog offers both, and the notebook
  connects to that compute through the PySpark connection type; Glue's `fineGrained` is documented for
  Visual ETL flows, not for the notebook.

So the only documented route by which a notebook Spark session inherits Lake Formation column and row
filtering is an EMR Serverless compute connection in `fineGrained` mode (EMR ≥ 7.2.0;
`spark.emr-serverless.lakeformation.enabled`, and AWS suggests ≥ 28 vCPU of quota against 24 without it).
That reaches D13 and the `restricted` column Stage 5 built to prove classification scoping: if decision 1
lands on Glue, column scoping lives on the Athena SQL path alone, a scope statement to write down.

This is a reading and not the decision: the two pages emphasise different paths, neither of us has seen
the surface, and a product claim assembled from two documentation pages is the evidence class the first
entry in this file flagged as ageing. On its face it argues *for* EMR Serverless, the opposite direction
from the reopening, one more reason to measure it.

One thing it settles travels to decision 2: with TIP unsupported on every notebook Spark path, the TIP
lever is a SQL/query-path lever only. Recorded in [`open-questions.md`](../plan/open-questions.md)
item 13; decision 2 is unchanged in substance.

### What decision 1 now needs

Two readings, both at the start of the stage:

1. Which of the four EMR Serverless endpoints a working session exercises: step 4.2's flow logs, under
   design A first. The corrected USD 0.06/h is a ceiling, not a measurement.
2. Whether a `fineGrained` EMR Serverless compute connection is usable from an IdC-domain notebook: the
   FGAC axis above, which no document answers unambiguously.

The propagation is already written: decision 5's category 1 lists `EMRServerless` as *following
decision 1*. Landing on Glue removes it from `US-3`'s allow-list, [`docs/SMUS.md`](../SMUS.md) and the
step 1.4 map in one commit (Lesson 14), and needs no blueprint, since Glue arrives as a project
connection.

### Files touched in this sitting

[`stage-06a-unified-studio.md`](../plan/stages/stage-06a-unified-studio.md) (decision 1's row and the Status
row), [`stages/INDEX.md`](../plan/stages/INDEX.md), [`docs/SMUS.md`](../SMUS.md) (the `EMRServerless` row:
the corrected number, the FGAC note, and *"pre-initialized capacity not used"* rewritten, since the service
keeps a kernel worker regardless), [`open-questions.md`](../plan/open-questions.md) item 13,
[`docs/REFERENCES.md`](../REFERENCES.md) (a new 2026-08-19 Spark-runtime block with its four pages),
`CLAUDE.md`, this file and [`INDEX.md`](INDEX.md).

Two housekeeping notes. The *Account pools* sub-bullet in `REFERENCES.md` had been left under the
PrivateLink entry instead of the 2026-08-16 documentation-pass block; re-homed. `check-plan-refs.py`
flagged a new hit that was a false positive: `STALE_SECTION_RE` is `\brows? \d+`, so *"decision row 1"*
reads as a stale row reference; the sentence was reworded rather than the rule loosened.

`make check` green. `make check-docs` red only where it already was: the pre-Stage-2 prose in
`stage-03-networking.md` and the `CLAUDE.md` size budget, which this sitting pushed further over (31.9 KB
against 20); the re-trim is owed at the stage's close. Nothing committed by Claude.

## 2026-08-20 — The stage re-read against Stage 5 closed

*Provenance: **Claude's hand throughout, on the user's request in this sitting**; no AWS write, and the
only AWS calls are the read-only `./aws/studio.py` before-reading and CLI `help` output. **One decision in
here is the user's** — the instruction to run the step 0 probes, recorded in the next entry with what they
returned. No identifier substitutions were needed: nothing in this sitting produced an account id.*

Stage 5 closed completely earlier today. This stage's prose was written 2026-08-16/19, so parts of it
describe a world that no longer exists. Staleness was the smaller half: two places where the plan, as
written, could not have been executed, and one where executing it exactly would have created the object
the stage exists to forbid.

### Method

Five reading lenses over the stage against Stage 5's outcomes, each finding then handed to an adversarial
verifier told to refute it and to default to refuted when uncertain. 23 candidate defects, 9 survived, 14
refuted. The refutations are kept below: several were right for reasons worth not re-deriving.

The first pass capped verification at the top 8 and left 15 unread; the cap was written into the harness
and reported by it, which is how it was caught. The sweep was re-run without the cap before anything was
applied.

### The defects that make the stage un-executable as written

The pass table sent step 1.6 to a slice that cannot do the work. 1.6's own body says the Athena Spark
deny lands in `awsds-org-scp-ou-interactive` through battery phase 4b, an Organizations document in
`terraform-live/identity/org-policies/`, appliable from Identity alone (`INV-15`). The table filed the
whole of step 1 under `data-governance/governance/` with `awsds-infra-data`, which cannot update an
organization policy (Lesson 35; the trap Stage 5's 4e hit at the keyboard). Now its own row, and the
build table gained the slice it never listed.

Step 2.6 prescribed widening the wrong variable: `consumer-data`'s `data_scientist_role_arn` to a list.
In the module that variable is the single-string `principal` of three `aws_lakeformation_permissions`
and the `Principal` of the key policy, so the instruction is either a plan-time failure or, if a future
reader "fixes" the type, a silent fan-out of the persona's `DESCRIBE`/`SELECT` re-grants over the project
roles, a Lake Formation grant this stage never takes and no row of the register carries. It is a new list
input now.

### Decision 6's false premise, and the project path as a fourth destination

Decision 6's recommendation rested on *"each project brings its OWN Athena workgroup, so the
one-workgroup-one-location ceiling dissolves"*. It does not dissolve: a blueprint-provisioned workgroup
writes into the project path, not into `awsds-<env>-derived`. That half was what made "Stage 11's scope
is unchanged" sound true. With it removed, the project path is a fourth designed destination, owed the
three things the derived zone already has: a row under `docs/GOVERNANCE.md` §Encryption, an expiry, and
a place in Stage 11's Macie/data-event scope, which `consumer-data/buckets.tf` declares because Stage 11
cannot discover it. It is the second, undesigned copy zone Stage 5 step 8's enforced output location was
written to prevent.

The error that hid it was in `docs/SMUS.md`: its "Three buckets in a member account" table listed
`awsds-<env>-athena` as a bucket. In the module, `athena.tf` creates a workgroup by that name and
`buckets.tf` creates one bucket, so the enforced results already live inside the derived zone and there
was never a third bucket. Corrected there.

### Step 0.2's probe, moved to the canary

Step 0.2 said to run `datazone create-domain` *"from any account outside the `Data` OU (e.g.
`awsds-infra-dev`)"*. `create-domain` is creation-shaped and has no `--dry-run`, and
[`aws/probes/README.md`](../../aws/probes/README.md)'s `safety` rule refuses exactly that outside
`Policy Canary`. If the deny does not fire, which is what the probe tests, the probe has created a
DataZone V2 domain in Development, the second interactive entry point D26 exists to forbid, with its own
blueprints and project roles. Moved to the canary, where the same accident is disposable.

Step 0 also gained, so a failure is not misread as the SCP: four pre-checks against the live organization
(the RCP's `PrincipalIsAWSService` exclusion, the `Data` OU document's three statements naming no
`iam:`/`datazone:`/`sts:` action, tag enforcement covering `ec2:RunInstances` only, and the managed
policy's real ARN under `service-role/`); a real throwaway execution role, because DataZone validates
before authorizing and a fake ARN measures nothing; and a V1 fallback, licensed because both condition
keys of the statement are version-independent, so the authorization decision is identical and only the
validation ahead of it is lighter.

The same misreading was live in the SCP battery. Its row 6 read *"any validation error about the role
= **allowed**"*, while `POLICIES.md` said the identical outcome *"measures nothing"*. The second is right
(Lesson 24). Row 6 corrected, with the real-role recipe and the V1 ladder.

### Readings the stage demanded and never recorded

Verification (xviii): where the project S3 path lands, by whose hand, and under which key; `docs/SMUS.md`
§S3 books that reading onto step 2.4 by name, the step named two questions and no bucket, and the
encryption key was in neither list. Verification (xix): which `aws:SourceVpce` an S3 call from a project
subnet presents; Stage 5 pass 4d routed that measurement to "Stage 6 step 4.2" by name, 4.2 framed its
whole reading as a cost question, and the instrument it named cannot answer it: gateway traffic crosses
no ENI, so flow logs are silent and the field is CloudTrail's `vpcEndpointId`. Both amendments they may
force are now budgeted in the build table; verification (viii) was narrowed so a reader cannot believe
the flow-log reading discharged either.

### What was left unchanged

`INT-05` keeps its stage column, and `docs/AWS_STATE.md` gains no row. Adding Stage 6 to either now would
assert as settled what verification (xix) exists to decide. They are joined in the sitting the
measurement returns, with the measured id in hand.

No Security Hub or AWS Config row in the Cost table. Stage 5 pass 6 turned Security Hub CSPM on org-wide
today, so every resource this stage creates is evaluated against FSBP; `docs/PRICING.md` and
`cost-model.md` own the rate, Stage 5 step 13 routes the re-read to Stage 12 and the trial-expiry reading
to Stage 11 step 4, and this stage creates neither resource and holds no lever over either (Lesson 34).

Decision 3's register entry keeps its superseded recommendation. The revocation is thirteen lines below
it in bold, the register's shape; decision 4 preserves its own the same way.

Nine other refutations, kept so they are not re-raised: no `identity/sso/` widening is entailed by
family-first (`…/results/*` already covers `results/<project>/`, and the runtime principal in a project is
the project role, not the persona; open question 13); `athena_workgroup_arns` is enumerated from
`consumer_data` remote state by design and a blueprint workgroup exists in no state it reads; step 0.4 is
about `sagemaker:Create*`, which 4e never touched; the three separate claims that 2.1 widens the drop-box
writer set without receiving `EXC-02`/OQ 19 are already answered by line 345's pointer to
`docs/GOVERNANCE.md` §Drop-box; and copying `docs/SMUS.md`'s gateway/interface reasoning into 4.2 would
have been the defect rather than the fix; that last refutation corrected the instruction given to the
audit, not the file under audit.

### Paperwork

`docs/plan/open-questions.md` item 19 gained its addressee: Stage 6 step 2.1 is the first consumer of the
crawler question, so it is read before that grant; the question had been recorded only at the end that
raised it (Lesson 34). The stage's Prerequisites row stops asserting a clean inheritance from Stage 5 and
names that residue. `docs/SMUS.md` §S3 item 1 gained the encryption-key field at the deferring end, so
both ends list the same fields.

Before-reading, `./aws/studio.py`, taken this sitting: `US-1` no unified domain in Data Governance;
`US-2` no SageMaker domain there either (the registry/runtime split holding, D26); `US-6` `datazone` reads
denied in Production (D28's headless control holding); `US-9` both deny statements absent from all six
persona sets. All four expected before this stage runs. The `FAILED` rows in section 10 are persona
`sso-session`s with no login, not findings.

`make check` green. `check-docs` red only on the three pre-existing pre-Stage-2 lines. Nothing committed.

## 2026-08-20 — Step 0 ran and did not close: the contrast came out flat

*Provenance: **Claude's hand, on the user's explicit instruction in this sitting** — "pode rodar os
probes". **The stage assigns step 0 to the user** ("the step 0 probes (they write)"), so this is an
authorized deviation for one sitting and not a change to the split; the stage file still reads **user**.
These were WRITE calls: three IAM roles created and deleted, four `datazone create-domain` attempts.
Account ids are redacted as `<Data Governance>` and `<Policy Canary>`, declared once here.*

### What ran

Sessions confirmed first: `awsds-infra-data` reaches Data Governance through `InfrastructureAccess`,
`awsds-policy-canary` reaches Policy Canary through `AWSAdministratorAccess`; the second is broader than
the first, which removes "the canary lacked a permission" from the explanations later.

A throwaway execution role was created in each account, trust on `datazone.amazonaws.com` for
`sts:AssumeRole`+`sts:TagSession`, `arn:aws:iam::aws:policy/service-role/AmazonDataZoneDomainExecutionRolePolicy`
attached, and `datazone create-domain` called against it. Every variant returned the byte-identical
string:

```
An error occurred (AccessDeniedException) when calling the CreateDomain operation:
Cross-account pass role is not allowed.
```

| Variant | Account | Result |
|---|---|---|
| `awsds-datazone-probe`, trust with `aws:SourceAccount`, `--domain-version V2` | `<Data Governance>` | the string above |
| same, retried after IAM propagation | `<Data Governance>` | the string above |
| same role, trust condition **removed**, V2 | `<Data Governance>` | the string above |
| same role, `--domain-version V1` | `<Data Governance>` | the string above |
| `awsds-datazone-probe`, V2 | `<Policy Canary>` | the string above |
| `AmazonDataZoneDomainExecutionRole` — the **conventional** name — V2 | `<Policy Canary>` | the string above |

Before each attempt the caller's account and the role's account were compared programmatically and
proved equal. `InfrastructureAccess` carries `AdministratorAccess`, and the `create-role` and
`attach-role-policy` calls that preceded the probe both succeeded, so no `iam:PassRole` deny is available
to explain it either.

### The finding

The contrast came out flat. The account the deny is written to miss and the account it is written to
catch answer with the same string, so neither call reached authorization, and
`DenyDataZoneDomainOutsideDataOu` is still unexercised in both directions, the state 1c recorded and this
step existed to leave behind.

Step 0's premise is wrong. The sub-step said a role "DataZone will accept (a throwaway role trusting
`datazone.amazonaws.com`)" was the missing ingredient, and its third outcome row said *"fix the role and
retry"*. The role was fixed four ways and there is no CLI fix of this shape; the probe needs a different
instrument.

This does not establish that DataZone forbids a same-account pass role: domains exist in the world. The
message is not attributable from its own text (Lesson 24), and a tool's failure is not a property of the
world (Lesson 30).

The next lever is the console, which builds its own execution role and names the fields it needs
(Lesson 16), or SageMaker Unified Studio's own setup path. The canary half runs in that sitting too: a
positive result alone cannot separate *the carve-out matches* from *the statement fires nowhere*.

### State left behind

Nothing was created. `datazone list-domains` reads `0` in both accounts after the attempts, and all three
probe roles were detached and deleted (`awsds-datazone-probe` in each account, plus the
conventionally-named one in the canary). The 0.2 relocation made earlier in this sitting mattered in the
counterfactual: had the negative half still named Development and had one of these attempts got past
validation, the "failure" would have been a DataZone V2 domain in the account D26 forbids one in.

Step 0 in the stage file now carries the measurement as a blockquote, including the sentence about what it
does not license. `make check` green. Nothing committed.

## 2026-08-21 — Step 0 rebuilt: the probe rides step 1.2's own creation act

*Provenance: **Claude's hand throughout, on the user's request in this sitting.** No AWS call at all —
this is a plan revision responding to the previous entry's measurement. **The sitting is continuous with
that one and crossed midnight**, which is why the measurement is dated the 20th and the replacement the
21st. No identifier substitutions were needed.*

The entry above measured step 0's CLI probe pair dead in both directions. For one sitting the stage
carried a step whose procedure was known not to work (Lesson 35). This entry is the repair.

### Why annotating the dead probe was not enough

A blockquote saying "this does not work" leaves the executor with an unrunnable step and no next move,
and leaves two other files pointing at the procedure as though it ran. The question the step exists to
answer, whether `DenyDataZoneDomainOutsideDataOu` reaches `Data` too, did not go away with its
instrument, so the repair names a different instrument.

### The replacement: step 0.1a

0.1a. There is exactly one `CreateDomain` this organization is going to issue anyway, step 1.2's
`aws_datazone_domain`. It rides the same API the CLI could not clear, in the same account, as the same
principal, so the apply *is* the positive probe, and the step's remaining job is to make it read as one:
stage it so the domain goes first (Recipe D, the sanctioned `-target`, so nothing is half-built around a
refused domain), and meet it with a three-outcome fork.

The third outcome, written down in advance: if Terraform inherits the same validation wall, the answer is
adoption, not force. Create the domain through the SMUS console setup path, which builds its own
execution and service roles and names every field it needs, then `terraform import` it. The fields AWS's
wizard fills in are what four hand-built roles could not synthesize (Lesson 16). The precedent is
Stage 2's `identity/sso/` and `identity/org-policies/`, adopted, none created; Lesson 35 attaches the
moment it happens: the module's create-path prose stops describing this domain.

### The canary half, replayed from CloudTrail

The negative half cannot be a console wizard: that would strand wizard-built roles in `Policy Canary` and
change the instrument between the two accounts, the defect that made yesterday's contrast unreadable:
both halves answered the same string because both failed upstream of the thing being compared.

So the replay is built from CloudTrail: once a `CreateDomain` has succeeded in Data Governance, its event
carries the request shape that clears validation. Rebuild that shape in the canary and replay it.
`AccessDenied` there → the deny fired, attributable because the same shape succeeded next door
(Lesson 24's different channel, supplied by the event). A domain created → the statement fires nowhere,
INT-12's forbidden fallback is already open; delete it and go to 0.3. Holding the instrument constant
across the two accounts is the property the flat contrast lacked.

### The Status row, born stale

`5df5a83` committed a Status row reading "step 0 is now runnable", written hours before the same day's
execution proved it was not: the same shape as the `CLAUDE.md` VPN bullet recorded in
[Stage 4's log](log-stage-04-vpn.md), prose describing state, written from the intention rather than from
a reading, in the commit that was about to make the reading available. Both were corrected from
measurements.

Two instances in one day is a pattern but not yet a lesson: `docs/plan/lessons.md` gets a new entry if it
appears a third time in a different shape. Recorded here and in Stage 4's log.

### The indexes that still pointed at the dead procedure

Annotating only the stage would have left both describing a probe that cannot be run (Lesson 35).

- `scp-battery.md`'s DataZone probe now carries the second measurement: the real role does not clear
  validation either, so the probe has no runnable CLI form today, the same standing as the snapshot probe
  measured un-runnable in 1c, and its future template is the CloudTrail-read request shape. The
  `check-plan-refs.py` gate caught this edit referring to a sibling probe by its row number; replaced
  with a stable reference.
- `POLICIES.md`'s `DenyDataZoneDomainOutsideDataOu` row reads *re-measured 2026-08-20*: still
  unexercised in both directions, no standalone CLI probe exists, the exercise moved to 0.1a. Its
  "attached but unexercised" effect is unchanged; it is now unexercised for a measured reason rather than
  an assumed one.

### Also revised in the stage

The 0.1 outcome table's third row keeps its "not evidence" reading and strikes its *"fix the role and
retry"* advice. The 0.2 and 0.3 triggers, the pass-0 row, the "who does what" sentence and step 1.2
itself now name 0.1a rather than the CLI pair, so the executor meets the fork at the moment of the apply.

`make check` green; `check-docs` red only on the three pre-existing pre-Stage-2 lines;
`check-identifiers` clean. Three files changed, nothing committed.

---

## 2026-08-21 — The pull-forward audited, and the re-cut

*Provenance: **Claude's hand throughout, on the user's request, in one sitting later the same day as the
entry above.** **No AWS call of any kind — not a write, not a read.** Every measurement below is `git` or
`grep` against this working tree. No identifier substitutions were needed.*

### What was asked

The user asked for the next step of the plan to be prepared. Preparing it surfaced that
`production/pki/` and `production/registry/`, named in the Prerequisites row as *"pulled forward and
**applied** before this stage"*, do not exist in `terraform-live/production/`, which holds only
`bootstrap/`, `egress/`, `foundation/` and `probes/`. The user then asked whether any previous session's
log records why it had not been done. This entry answers that question; the answer is structural.

### The audit

Run as a fan-out over five corpora (the stage logs, the stage and decision files, the git history, the
cross-cutting plan files, and the executable half: `scripts/`, `aws/`, both Terraform trees), then two
adversarial passes against the result and a synthesis. Every load-bearing citation was re-checked by
hand. The three commands that decide it:

```
git log --all --oneline -S "Pulled forward and applied before this stage" \
    -- docs/plan/stages/stage-06a-unified-studio.md
f44559f review stage 6. proceding stage 3.

git show --stat f44559f
 14 files changed, 1924 insertions(+), 720 deletions(-)        # zero under terraform-live/

git log --all --diff-filter=ADR --name-only \
    -- 'terraform-live/production/pki*' 'terraform-live/production/registry*'
                                                               # empty, every ref
```

So: the clause entered on 2026-08-16, in a documentation-only commit, and the two paths have never been
added, deleted or renamed anywhere in the history. Nothing was deferred, attempted or torn down.

### The finding

No file records a reason, because there was no event to record. Supporting reads, each a `grep` over the
tracked tree:

| Where a reason would live | What is there |
|---|---|
| `docs/plan/history.md` | no match for pki / registry / ECR / CodeArtifact / D36 — and per that file's own contract a row is earned only once something is *provisioned*, so the silence is the policy working |
| `docs/AWS_STATE.md` | no match for either slice: the gap is not filed as a known exception either |
| this log file | `grep -ic 'pki'` returns **0** through six entries; its only `registry` token is D26's registry/runtime split |
| the corpus generally | when something *is* weighed for pulling forward, this log tables it and records the verdict — the 2026-08-19 entry does exactly that for five candidates. Neither slice ever entered such a table |

The tense disagreement was four-sided, and the isolated party was this stage: Stage 7 states the same
pull-forward in the future tense (*"Pass 0 … runs before Stage 6"*), `production/bootstrap/pki-key.tf`
schedules the slice at *"Stage 7"*, written 2026-08-15, one day before the Stage 6 clause, and D36's own
*Referenced by stages* row never listed Stage 6.

What had been executed is the lower half of D36: `production/bootstrap/pki-key.tf`, applied 2026-08-15
(Stage 2 step 3.4), the second state key, `alias/awsds-prod-tfstate-pki`, ~USD 1/month, encrypting
nothing until its slice exists. Three further name-only pre-wirings, all for `pki`: the `RANKS` entry,
`NEVER_DESTROY = {("production", "pki")}`, and `gen-backend-hcl.py`'s usage example. For `registry`
there was nothing, not even a rank, and an unranked slice name raises at import, so a
`production/registry/` written today would have failed `make check` before it could be applied.

Nothing in the repository would have surfaced this before it bit. `./aws/studio.py` never asks;
`./aws/supplychain.py` reads ECR, CodeArtifact and the CA parameter but gates its whole note→fail flip on
`built = bool(host_rows)`, the GitLab host, two stages away, so it stays green over a missing pass 0;
`scripts/slices.py` validates the declared `SLICES` table against the tree and would not look for a folder
nobody declared.

### The re-cut, on the user's instruction

Decided by asking, per piece, who consumes it before Stage 7 ends:

- `production/pki/` → Stage 7 pass 1, with the leaves. Its only Stage-6-time consumer was step 5.0's
  image, and the only names the root lets a container trust are served by nothing until Stage 7, whose
  own step 2.4 defers the leaves for that reason. D36 §3 amended; the cost is named: new Stage 7
  step 2.6 rebuilds and repushes the `dev-env` image with the root, in the sitting that first has
  something to clone (INT-09 already lives there). Step 5.0 keeps an empty CA-install layer so 2.6 fills
  a blank instead of editing a build.
- `production/registry/` stays a prerequisite, narrowed to what this stage consumes, and becomes this
  stage's pass 0. Step 5 of Stage 7 splits: 5.a, the `base`/`dev-env` repositories, CodeArtifact, the
  slice's KMS key and the D35-map consumer policies, authored there and applied here; 5.b, the
  pull-through cache and the per-application repositories, which nothing before Stage 7 pulls from.
- The obligation moved out of prose into structures an executor reads: a build-table row, a pass-table
  row, a sentence in the ordering paragraph, and the `registry` rank in `layers.py` (added ahead of the
  slice, for the import-time reason above).

### Files changed in this sitting

`docs/plan/stages/stage-06a-unified-studio.md`, `…/stage-07-gitlab-runners-ecr.md`,
`…/stage-08-cicd-pipelines.md` (step 1.1's `Dockerfile` requirement list), `…/stage-03-networking.md`
(step 8.4's CodeArtifact domain), `…/stages/INDEX.md`, `docs/plan/decisions/D36-internal-pki.md` (§3 and
the Status line), `docs/plan/decisions/INDEX.md`, `docs/plan/conventions.md` (both slice comments),
`docs/plan/integrations.md` (INT-01 and INT-19, where each surface takes the root, recorded at the
receiving end), `docs/GENERAL_PLAN.md`, `CLAUDE.md`, `scripts/tfhygiene/layers.py`, `docs/log/INDEX.md`.

Not written: a `docs/plan/history.md` row; nothing described by the amendment has been provisioned, which
is that file's bar.

### Lesson 37 promoted

The entry above recorded two instances of *prose describing state, written from the intention rather than
from a reading*, and said a third in a different shape would make it a lesson. This is the third, and the
first to survive five days and two full stage reviews. `docs/plan/lessons.md` gains it and `CLAUDE.md` the
recognition key: the tell is a clause carrying no date, no measurement and no verdict while its
neighbours in the same row carry all three, and the risk concentrates in claims about another stage or
another account, which no gate reads and no owner re-reads.

`make check` green; `check-docs` red only on the pre-existing pre-Stage-2 lines, byte-identical to the
baseline at `HEAD`; `check-identifiers` clean. Nothing committed.

## 2026-08-21 — Passes 0, 1 and 2a applied, and verification (i) answered in both directions

*Provenance. **Claude's hand throughout, and the user ran nothing.** Three authorizations, all given by
the user in this sitting: the standing one that opened it — *"prepare todos os artefatos e autorizo o
terraform apply para tudo que não depender de decisão minha"* — and two asked for and granted mid-sitting,
for the git commits with their module tags and for the two probe batteries. **The stage file assigns
0.1a's canary replay and 1.6's phase-4b probes to the *user*; running them here is an authorized
deviation, named rather than absorbed.** One mechanical substitution, made here and nowhere else:
**account ids → the account's name**. Nothing else is edited — the organization and policy ids, the
`AWSReservedSSO_*` suffix and the error wording arrived as they read; the e-mail inside the one pasted ARN
becomes that user's role, as every entry in this repository does.*

*The session was the **infrastructure user** throughout (`felipenoris+infrastructure_user@…`), through
`InfrastructureAccess` in each account's own `awsds-infra-*` profile — and through
`AWSAdministratorAccess` in `Policy Canary`, which is what `awsds-policy-canary` reaches.*

### What ran, in order

Each apply was planned to a file outside the repository, applied from that file, and re-planned. Every
re-plan read `No changes`.

| # | Slice / act | Profile | Result |
|---|---|---|---|
| 1 | `production/registry/` | `awsds-infra-prod` | `14 added` |
| 2 | `sandbox/sagemaker/` | `awsds-infra-sandbox-1` | `7 added` |
| 3 | `development/sagemaker/` | `awsds-infra-dev` | `7 added` |
| 4 | `identity/sso/` | `awsds-infra-identity` | `0 added, 6 to change, 0 to destroy` |
| 5 | `data-governance/governance/` | `awsds-infra-data` | `5 added` — the domain `dzd-d8yrvx1ko7im6o`, `AVAILABLE`, `V2` |
| 6 | `identity/org-policies/` | `awsds-infra-identity` | `0 added, 1 to change, 0 to destroy` |
| 7 | both `*/sagemaker/` again | as above | `1 added` each — the step 9.1 log group, added to the module in the same sitting |
| 8 | 0.1a's canary replay | `awsds-policy-canary` | `AccessDeniedException`, below |
| 9 | `scp-battery.py --phase ou` | six profiles | `25 as expected, 0 unexpected, 7 not measured` |

No `[E]` slice was applied. Their lifecycle is `make up` / `make down` (D11), and the runbook lists a
hand-apply of one under *what you never do*; design A's DNS Firewall was written, validated and planned
(`25 to add` against a torn-down `sandbox/egress/`) and left waiting. `make status` reads USD 0.0052/h at
the end of the sitting, the `[D]` VPN host and nothing else.

### Step 0.4, before the first apply of the domain slice

`terraform plan` of `data-governance/governance/` renders five resource changes: one
`aws_datazone_domain`, two `aws_iam_role`, two `aws_iam_role_policy_attachment`. No `aws_sagemaker_*` and
no `awscc_sagemaker_*`. The premise that makes the `Data` OU's `sagemaker:Create*` deny free holds, and
`./aws/studio.py` `US-2` keeps it read after the fact.

### Verification (i)

Positive. Apply #5 issued `CreateDomain` from Data Governance and it succeeded in 16 seconds: outcome 1
of 0.1a's three-way fork; the console plan B and the V1 fallback were never needed.

Negative, in the same sitting. Two throwaway roles were created in `Policy Canary`, an execution role and
a service role, trust and managed policies copied from the two the apply had just built, and the
identical call replayed there:

```
aws datazone create-domain --profile awsds-policy-canary --region us-west-2 \
  --name awsds-probe-canary --domain-version V2 \
  --domain-execution-role arn:aws:iam::<Policy Canary Account>:role/awsds-datazone-probe-exec \
  --service-role         arn:aws:iam::<Policy Canary Account>:role/awsds-datazone-probe-svc
```

```
An error occurred (AccessDeniedException) when calling the CreateDomain operation: User:
arn:aws:sts::<Policy Canary Account>:assumed-role/AWSReservedSSO_AWSAdministratorAccess_59a09ed7d34a9cd1/<the infrastructure user>
is not authorized to perform: datazone:CreateDomain on resource:
arn:aws:datazone:us-west-2:<Policy Canary Account>:domain/* with an explicit deny in a service control
policy: arn:aws:organizations::<Management Account>:policy/o-4z1leiit0c/service_control_policy/p-1fp032g8
```

`describe-policy` resolves that id to `awsds-org-scp-baseline`. So `aws:PrincipalOrgPaths` does populate
for DataZone, the `ForAllValues`-over-an-empty-set failure mode did not fire, and
`DenyDataZoneDomainOutsideDataOu`, *attached but unexercised* in every reading since 1c, is exercised in
both directions. The instrument was held constant across the two accounts, the property the flat contrast
of the fifth entry lacked.

It also explains that flat contrast, by measurement. The four variants of 2026-08-20 passed
`--domain-execution-role` and no `--service-role`; this replay passed both and reached authorization,
from the same CLI on the same machine. `Cross-account pass role is not allowed` was DataZone objecting to
the absent service role, in a message that names neither the field nor the account. The V1 fallback note
had suspected it in one clause (*"a V2 domain may also demand `--service-role`"*) and the probe never
tested it.

State left behind: none. Both probe roles were detached and deleted in the same sitting;
`list-domains` and `list-roles --query 'Roles[?starts_with(RoleName,\`awsds-\`)]'` both read empty in
`Policy Canary`.

### Phase 4b, for the amendment applied at #6

`./aws/probes/scp-battery.py --phase ou`, the four rows `probes.py` gained this sitting plus one that
already existed:

```
note ou dev      deny  DENY-NOT-SCP                interactive: athena:StartSession (1.6; Athena names no policy - see prod row)
note ou sandbox1 deny  DENY-NOT-SCP                sandboxes: athena:StartSession inherits Interactive's deny (1.6)
ok   ou prod     allow ALLOWED reached-authorization  workloads: athena:StartSession still authorized (1.6 contrast)
ok   ou dev      allow ALLOWED reached-authorization  interactive: athena:StartQueryExecution STILL WORKS (1.6's negative probe - D13)
ok   ou sandbox1 allow ALLOWED reached-authorization  sandboxes: athena:StartQueryExecution still authorized (4e contrast)
```

This settles three things; only the first was expected. The deny reaches both Interactive accounts,
Sandbox by inheritance through the nested OU that carries no document of its own (D37). The negative
probe passed: `StartQueryExecution` still reaches authorization in both, so the amendment did not take
D13's query path with it. And `StartSession` authorizes before it validates: 4e measured that for
`StartQueryExecution` only, and Lesson 21 forbids carrying it across actions, so it had to be read here.
The seven `not measured` rows are pre-existing: `ec2:RunInstances` / `RequestSpotInstances` in the two
accounts that have no VPC.

### Readings taken from the account and the providers

- The SMUS managed-policy family, read from `iam list-policies --scope AWS`. What exists:
  `service-role/SageMakerStudioDomainExecutionRolePolicy`,
  `service-role/SageMakerStudioDomainServiceRolePolicy`,
  `service-role/SageMakerStudioProjectProvisioningRolePolicy`,
  `AmazonDataZoneSageMakerManageAccessRolePolicy`. What does not, though each is a plausible guess:
  `SageMakerStudioProjectRoleForManageAccessPolicy`, `AmazonDataZoneSageMakerProvisioningPolicy`.
  A fifth exists and was not used: `service-role/SageMakerStudioQueryExecutionRolePolicy` reads as an
  Athena federation role (`glue:GetConnection`, an Athena spill bucket, `lambda:InvokeFunction`), and
  nothing in this design federates a query, so creating it would be a principal nobody chose.
- `athena:UpdateSession` is in no Athena API model. The botocore model shipped with the installed CLI
  (`athena/2017-05-18`) carries `StartSession`, `TerminateSession`, `GetSession`, `GetSessionStatus`,
  `GetSessionEndpoint`, `ListSessions`, `ListNotebookSessions` and `StartCalculationExecution`, and no
  `UpdateSession`. Shipped in the statement anyway, since it is AWS's own sample and denies nothing while
  costing nothing, with `StartCalculationExecution` added beside it: `StartSession` choking a calculation
  by dependency was a *should*, and the API takes a `SessionId` obtained however.
- `awscc_datazone_environment_blueprint_configuration` carries `environment_role_permission_boundary`
  and `aws_datazone_environment_blueprint_configuration` does not, read from
  `terraform providers schema -json` on both pinned providers.
- `PutEnvironmentBlueprintConfiguration` takes a `domainIdentifier` and no account parameter, so the
  account it configures is the caller's. The stage's pass table had the resource in the domain account;
  step 1.4's own body said *"user applies as that account's profile"* and was right.

### Hygiene the sitting produced

- The new slices locked `hashicorp/aws` at `6.61.0` while every slice before them holds `6.60.0`, both
  inside `~> 6.60`. Left as it landed; the platform coverage was fixed: `terraform providers lock` re-run
  for `darwin_arm64`, `linux_amd64`, `linux_arm64` on all four new slices, because Stage 2 step 6.3's
  reason is the Stage 7-8 runners failing `init` with a checksum error that reads like an attack.
  Re-planned `No changes` afterwards, all four.
- `versions.tf` stopped being byte-identical in every slice, in three of them: the two `sagemaker/`
  slices and `governance/` declare a second provider (`awscc`). The `aws` block is untouched, each file
  says why in place, and `terraform-live/README.md` records the exception.

### What was not done

No `[E]` apply (above). No log entry until this one was asked for. No `docs/plan/history.md` row: the two
things this sitting changed about the plan, the blueprint configuration's owning slice and the pass table
split, describe objects provisioned in the same sitting, so the correction and the build are one event.
`scripts/down-studio-apps.py` deletes apps but not spaces by default: step 8.3 puts only the running apps
in `[E]`, a space is an EBS volume plus whatever was not committed yet, and `--spaces` is the opt-in.

### Files, commits, and what is owed

Two commits on `claude/stage-06-unified-studio`, in Recipe B's order. Commit 1, `terraform-modules/`
alone: `ecr-repo/`, `sagemaker-denies/`, `sagemaker-prereqs/` (new) and `vpc-egress/dns-firewall.tf`. Then
`ecr-repo-v0.1.0`, `sagemaker-denies-v0.1.0`, `sagemaker-prereqs-v0.1.0`, `vpc-egress-v0.2.0`, pushed with
`--tags` and each one confirmed on origin with `git ls-remote` before commit 2 (§3). Commit 2: the four
new slices, the amended ones, `scripts/`, and the documentation. The four applied slices were then
re-initialised against the pushed tags rather than the local paths the authoring plans used, and all four
re-planned `No changes`, which says the tag serves exactly the code that was applied.
[PR #24](https://github.com/felipenoris/AWS-DataScience/pull/24).

`make check` green. `make check-ou` green. `check-docs` red only on the pre-existing pre-Stage-2 lines.
`./aws/studio.py` 0 FAILED: `US-1`, `US-2`, `US-6` and both `US-9` rows pass; `US-3` and `US-4` read
`note`, the correct reading before an account association exists. `./aws/supplychain.py` 0 FAILED, and
`SC-7` reads both ECR repositories and the CodeArtifact endpoint cross-account from both Interactive
accounts, 0 images visible before step 5.0. `./aws/org-policies.py` and `./aws/datalake.py` both clean.

Owed, none of it code: the account association in the console (1.3, no public API), which gates the row
in `backend.SMUS_ASSOCIATED`, the second apply of both `sagemaker/` slices (the blueprint configurations)
and the second apply of `governance/` (the two project profiles); the `base`/`dev-env` image build and
push (5.0); then passes 3, 4 and 5. Decisions 1, 2 and 6 remain in-stage; decision 2 is coded as
`enable_trusted_identity_propagation = false`, following the grain Stage 5 chose, and flipping it reopens
Stage 5's decision 6 rather than a parameter change.

## 2026-08-21 — The plan reviewed against the build

*Provenance. **Claude's hand throughout, on the user's request in this sitting** — *"revise o plano com base
nos achados da sessão"*, after *"fiz o merge do PR, sincroniza a pasta local"* — plus a separate
authorization, given at the end, for the commits, the module tag and the pull request. **The user ran
nothing.** One AWS write is recorded below and it was covered by the standing `terraform apply`
authorization of the sitting above; everything else in this entry is reading, editing and measurement. **No
identifier substitution was needed in this entry.***

### The sync and the post-merge tag check

`main` at `f828730`, worktree clean, `claude/stage-06-unified-studio` deleted. The merge was a rebase
merge, so all three commit hashes moved and all four module tags came out `orphaned`, which
[`terraform-changes.md`](../plan/runbooks/terraform-changes.md) §3 says is the normal outcome and instructs
you not to fix. What it asks for is the content check, one command per module:

```
git rev-parse "<tag>^{}:terraform-modules/<name>"  vs  "main:terraform-modules/<name>"
```

Four out of four identical: `ecr-repo` `2e8e0af…`, `sagemaker-denies` `3c75d54…`, `sagemaker-prereqs`
`8fdc99b…`, `vpc-egress` `5791bf7…`, so every tag serves exactly what `main` carries and no version bump
was owed on the merge. The first attempt at this check produced four false DIFFERENTs, because in zsh
`"$t:terraform-…"` applies the `:t` history modifier to the variable. The shape that works is
`"${t}^{}:path"`, and the `^{}` also dereferences an annotated tag.

### The review

Six lenses over the surfaces a build sitting can invalidate (the decision files, the stages that come
after, the cross-cutting documents, cost, the gates, and "is what is recorded actually true"), with every
candidate finding verified adversarially against the repository before it counted. 97 candidates, 37
survived, 20 edits after deduplication; 104 agents, ~70 minutes. The refutations were kept: fourteen are
variations on *this is already written two files away*, and in a repository whose rule is one copy per
fact, a restatement is a defect. Three refuted ones read like findings and are not: a `history.md` row is
not owed (its bar is "after provisioning", and what changed describes objects that are not provisioned);
decision 2 has not been taken silently by a default (`profiles_enabled` is false, so the `for_each` is
empty and no apply can take it); and `CLAUDE.md` gets nothing (its Current position is already over
budget, and every fact below has an owner elsewhere).

### Defects in the sitting above, both Claude's

1. Seven executor instructions named the wrong table. Six files told whoever runs step 1.3 to add the
   row to `backend.SMUS_MEMBERS`. The flag that gates the second apply reads `SMUS_ASSOCIATED`. Following
   the instruction is a no-op: `blueprints_enabled` stays false, pass 2c re-plans `No changes`, and the
   reader concludes the association did not work. The worst instance assigned the *decision* table the
   *measurement* table's defining property ("a table whose rows are measurements, not intentions").
2. `profiles_enabled` reverses, and nothing said so. It feeds a `for_each` in `governance/profiles.tf`,
   so a member added to `SMUS_MEMBERS` while `SMUS_ASSOCIATED` lacks it takes the flag back to false and
   the next `governance/` apply destroys the project profiles that already exist, or fails, if projects
   hang off them. The rule is an ordering: once a profile exists, the `SMUS_ASSOCIATED` row is written
   before the `SMUS_MEMBERS` row. The property is now in `backend.py`; the ordering went to Stage 14
   step 4, the step that performs it, which until today read "associate the new Sandbox … and configure
   the ML blueprint into it", a sentence naming a blueprint that does not exist and hiding six ordered
   acts, two of them different applies of one slice.

### The single-platform lock files

Setting up the three-platform lock for the four new slices made it visible: three slices carried one
platform, `{data-governance,development,sandbox}/data/`, byte-identical to each other, one `h1:` hash
each, where every other slice carried three. Stage 2 step 6.3 has required three since 2026-08-15 and
nothing had ever read a lock file.

The failure mode was measured, and it is two different things: with the `TF_PLUGIN_CACHE_DIR` this
repository mandates, Terraform has a directory and not a zip, so it can only compute an `h1:`; there is
none for that platform and `init` fails outright, with a checksum error that reads like a supply-chain
attack. Without the cache it verifies against the 16 `zh:` hashes the registry signs, appends the missing
`h1:` and silently rewrites a committed file. The consumers are Stage 7-8's runners (Linux, both
architectures) and Stage 8 step 6.2's GitHub Actions job.

Fixed by copying `sandbox/foundation`'s lock over the three, step 6.3's own instruction, rather than by
`terraform providers lock`, which re-resolves `~> 6.60` and would have carried three applied `[P]` slices
to 6.61.0 and manufactured a third version island. All three re-planned `No changes` afterwards and the
`init` did not rewrite them.

It landed with a gate in the same commit, `scripts/check-provider-locks.py`, in `make check` and in
`pre-commit`. The negative control was run: two `h1:` hashes were removed from one slice on purpose, both
of its checks fired (the platform count, and the subset-of-a-sibling-at-the-same-version test), and the
file was restored. It reports the version census (`aws 6.60.0 ×20, 6.61.0 ×4, awscc 1.98.0 ×3`) without
failing on it, because the split was accepted the day before, and its header states what it cannot see:
a lock file records no platform name, so counts and sets are all it can compare.

### The cost cluster

- The KMS enumeration resolved to ten keys; twelve were measured live (`list-aliases` across the five
  profiled accounts). None of the three Stage 6 keys matched any clause of it. Both `cost-model.md` and
  `PRICING.md` §2 now say thirteen at N=1, and the attribution of D36's key is corrected: it is
  `alias/awsds-prod-tfstate-pki`, created by `production/bootstrap/` on 2026-08-15, and
  `production/pki/` has still never existed.
- The unit is a key version, not a key. The offer file prices *"$1 per customer managed KMS key
  version"*, and every CMK here rotates at the 365-day default (`True 365`, measured on six keys). So the
  count cell is a year-one figure: the Stage 2 keys reach two versions around 2027-08 and three around
  2028-08. Recorded as a rule beside the row rather than as a rate, so §0's "every number came from the
  bulk API" stays true.
- The Floor range was not moved. Two independent re-sums of the same column during the review disagreed
  on the base by half a dollar, and that row already holds an unapplied −USD 2-4.5 Config correction. A
  dated note instead, and the recompute stays Stage 12 step 5's.
- A business unit costs three CMKs, not two: its Sandbox is an Interactive account and now hosts SMUS
  projects too. D35's own parenthetical became a pointer, so the enumeration has one copy.
- `datazone` took the Interactive accounts from 11 endpoints to 12. That was the previous sitting's own
  edit and it was not propagated: `layers.py`'s `usd_per_hour` (0.160 → 0.170), `PRICING.md` §3 in both
  region columns, the two hourly summaries, `cost-model.md`, Stage 3's table and `aws/egress.py`. `make
  status` had been under-reporting the burn by a cent an hour per account. `egress.py` carried
  "~USD 4.08/day" in one place and 3.84 in another for four days (the 2026-08-17 NFS-removal commit
  decremented one and not the other), and `datazone` has now made the stale figure accidentally right.
  Both are stated from the same arithmetic so the next change moves them together.
- D12 stopped carrying a second era of arithmetic. Its "~USD 21-27/month floor … roughly USD 29-31" were
  the pre-D29/D31 numbers `cost-model.md` retired on 2026-08-08 as understatements, while the revision
  trigger four lines below already read USD 29-43 (Lesson 7). It now points at the file that owns the
  projection and carries no figure.

### The one AWS write: the registry key's consumer statement narrowed

A cross-account ECR pull needs the repository policy and no KMS grant. ECR creates two grants on the
repository's key for itself at repository creation and makes the `Decrypt` call on the caller's behalf;
`REFERENCES.md` has carried that page since it deleted half of Stage 9's old step 7, and Stage 9 says it
in three places. The registry key's consumer statement named `ecr` beside `codeartifact` anyway, and the
INT-01 sentence written the day before claimed `SC-7` proved "the repository policy and the key policy
agree". It proved neither half: `describe-images` decrypts no layer.

Narrowed to `kms:ViaService = codeartifact` alone, where the pair is real because CodeArtifact assets are
decrypted as the reader; applied (`0 to add, 1 to change, 0 to destroy`), re-planned `No changes`, and
read back from `get-key-policy`: three statements, one `ViaService`, `codeartifact.us-west-2`. Still
unmeasured, stated in the file itself: Stage 6 step 5.1's first real cross-account pull is the test, and
if it fails on KMS the AWS page is wrong and the fix is one service name.

### Other corrections, each in the file that owns it

`layers.py` said the domain had "three IAM roles" where `governance/iam.tf` heads itself *TWO, NOT THREE*;
the count was copied from the `aws-ia` module's shape and was never true of this slice. `GLOSSARY.md` and
`SMUS.md` still routed a reader to that module and to the wrong step number. Verification (ii) had never
recorded its own answer (it lived only in a tree comment in `conventions.md`), and step 1.2's "consume
the module selectively" is now marked superseded, since it is the instruction that re-seeds the error.
"The ML blueprint" appeared in six places and names nothing; the per-project SageMaker AI domain comes
from `Tooling`. `aws/INDEX.md` said three probes would really act where `probes/README.md` says seven, and
still described the supply-chain baseline in the future tense. `US-3` read empty on success and on
failure (Lesson 13): it looked only in the domain account, where a blueprint configuration must never
appear. It now reads every member account too, since the configuration belongs to the account that
called the API, and its verdict is split by column: `pass` for an empty domain account, `note` per member
until its association exists.

A new verification (xx) was added: `alias/awsds-<env>-project` is referenced by nothing today, no
blueprint regional parameter and no Tooling parameter takes a key, so USD 2.00/month is being paid for
two CMKs whose purpose is written in the future tense. The branch is made explicit (name the parameter,
or delete them).

### Files, commits, and what this sitting did not do

Two commits on `claude/stage-06-plan-review`, in Recipe B's order: the module alone, then
`sagemaker-prereqs-v0.1.1` pushed and confirmed on origin, then the callers and everything else. The
module diff is one comment block and one variable `description`, no behaviour, but the tag would
otherwise stop serving what `main` carries, which §3's post-merge check calls a real problem. Both
`*/sagemaker/` slices were re-initialised against the new tag and re-planned `No changes`.

`make check` green with the new ninth gate in it; `make check-ou` green; `check-docs` red on exactly the one
pre-existing line it was red on before (compared against a stash of the baseline, not assumed); checkov
854/0; every one of the nine applied slices re-plans `No changes`; `./aws/studio.py`, `./aws/supplychain.py`,
`./aws/org-policies.py` and `./aws/datalake.py` all 0 FAILED.

Not done: no `docs/plan/history.md` row, for the reason the seventh and eighth entries reached; that
file's bar is *after provisioning*, and what changed here describes objects that are not provisioned. No
`CLAUDE.md` edit. No new lesson: the candidate was *an error message that names a cause which is not the
cause*, refuted as an instance of Lesson 24 standing on Lesson 30.

---

## 2026-08-21 — The build code and the build host: `images/`, `sandbox/buildbox/`, and the VPN host's second job

**Claude's hand, on the user's request, across two asks in one sitting.** The first was *"escreve os
Dockerfiles"*; the second re-scoped where they would be built. Nothing before the applies section is a
measurement of a running system: that section was written after they ran, and every sentence before it
describes code, documentation and readings taken from publishers' metadata.

### The BYOI requirement, corrected

Step 5.0 named the SMUS BYOI requirement as *"base on `jupyterlab/default`, health check on 8888"*. Read
against the specification, `jupyterlab/default` is the Base URL from the health-check section
(`jupyterlab/default/api/status`; one application, always named `default`); the required base image is
`public.ecr.aws/sagemaker/sagemaker-distribution`, ≥ `2.6-cpu`, which already carries the extensions
without which an image will not run in SMUS. Building to the old sentence would have produced an image
the service refuses. Three more constraints the summary did not carry, each now enforced in the files: no
`ENTRYPOINT` (the page says adding one *"will not work as expected"*; the distribution's `_entrypoint.sh`
must survive, and a custom one is a `ContainerConfig` setting); `/opt/ml`, `/opt/.sagemakerinternal` and
`/var/log/studio` are AWS's; and the space's EBS volume mounts at `/home/sagemaker-user` on a path that
cannot be changed.

The ancestry is forced from both ends. Stage 8 step 1 wants one ancestor, application images `FROM
base`, so that D17's *"promote only the code"* is true by construction; the BYOI spec wants the notebook
image to descend from the distribution. The only shape satisfying both is `base` being the distribution
plus this project's layer, with everything else descending from it. The cost: an ETL container inherits
a JupyterLab distribution it never opens. The alternative, a slim application base beside a
distribution-rooted `dev-env`, is the *"two independently built images"* Stage 8 rejects.

### `images/`

`base/` and `dev-env/`, their package sets as plain text files (the data scientist owns them,
`ORGANIZATION.md`'s *Dev Env Steward*, and a merge request against a list is reviewable in a way one
against a `RUN` line is not), and a README carrying the seam. Every pin came from the publisher's own
metadata on the day: the base by digest read anonymously from the public registry's Docker Registry v2
API (no IAM action, so `DenyEcrPublicEntirely` does not reach it), Julia's sha256 from `versions.json`,
`rustup-init`'s from its published `.sha256`.

Three build-time assertions carry the discipline the Stage 8 pipeline will enforce until it exists. The
activity-monitor extension is checked, not installed: the base is documented to carry it, and
re-installing would paper over a base that stopped shipping it, whose symptom is an app billing all night
(`US-7`/`US-10`). The CA-root count is asserted in both directions, so Stage 7 step 2.6 flipping
`CA_ROOTS_EXPECTED=1` cannot half-happen. The Julia kernelspec is relocated and then asserted, because
`IJulia.installkernel` delegates to `jupyter kernelspec install --user` when a `jupyter` is on the PATH,
and there is one, which lands the spec in root's home, invisible to `sagemaker-user`, failing later as
*"Julia is missing from the launcher"*.

The CA layer went into `base`, not `dev-env`, a deviation from the sentence Stage 7 step 2.6 was written
with: `dev-env` is `FROM base`, and one intent enforced in two places diverges (Lesson 33). Step 2.6 now
says it rebuilds both, with the BuildKit registry-cache note that keeps the re-push to the changed layer.

Four defects in Claude's first draft, found by re-reading it (there is no docker on this laptop, so none
of it has been built): `ARG` does not survive `FROM`, so three provenance LABELs would have recorded the
empty string; `pip config set` defaults to the user level, so run as root it lands in `/root/.config` and
holds for the rest of the build and not at runtime; a `sed 's/[^,]*/"&"/g'` join emits `""` artifacts at
every comma; and `rustup-init --component rustfmt clippy` needed the repeated-flag form.

### The re-scope

The user then set the base image to `4.3.0-cpu` by name (digest measured here: `sha256:7f5d9c64…`,
amd64, Ubuntu 24.04, 24 layers ≈ 3.93 GB compressed, built 2026-07-10) and moved the build off the
laptop. Two measurements say it had to move: the distribution publishes `cpu`/`gpu` suffixes and no
`arm64` variant, and SMUS spaces run on x86, while this laptop is `arm64` with no docker installed.

### `sandbox/buildbox/`, the `[E]` build host

`t3.xlarge`, 64 GiB, both selectable in a tracked `instance_type.auto.tfvars` that mirrors
`sandbox/vpn/`'s down to the name and the two keys, with one difference written on both: there the host
is `[D]` and the disk is a standing commitment EBS will not shrink; here it is `[E]`, so a wrong value
costs one teardown. In: nothing reaches it except from the WireGuard client range; the shell arrives over
Session Manager, which needs no inbound rule. Out: through the WireGuard host, with no NAT gateway
anywhere; `egress/` is not a prerequisite and need never come up for a build, 0.170 USD/h not spent.

It is the isolated tier, a choice between two conflicts. The private tier's default route belongs to
`egress/` under `egress_mode=A`, and two slices writing `0.0.0.0/0` into one route table is a collision.
The isolated tier has no default route by construction, the property that leaves room for one, and the
premise `sandbox/probes/`'s perimeter probe measures. So the conflict was moved to a slice that is not
normally up, and made a control: `./scripts/buildbox.py` refuses to apply while a probe instance exists
(Lesson 5).

The host cannot push. Its role carries `AmazonSSMManagedInstanceCore` and no `ecr:`: the Production
registry grants the Interactive accounts a pull and nothing more, so a push from Sandbox is refused at
the far end anyway, and granting the near half of a permission the far half denies would produce a role
that reads as if it could publish (Lesson 5).

### The VPN host's second job

`wireguard-v0.4.0` adds `vpc_nat_cidrs`. Filled, it turns source/destination checking off and adds one
MASQUERADE plus two FORWARD rules per range. The module's existing comment argued for keeping the check
on, and that argument was only ever about the tunnel. Source/dest checking is applied by the ENI on the
way in as well as out: a packet from the isolated tier carries the host's address neither as source nor
as destination, so EC2 drops it before the kernel could route or masquerade it. No `iptables` rule
recovers from that: the masquerade makes the outbound leg legitimate, the attribute is about the inbound
one.

Two details are the reusable part. The rules ride `wg0`'s `PostUp`, not the user data, because this host
is `[D]`: user data runs at first boot only, so a rule written there is gone after the first stop, while
`wg-quick` re-runs `PostUp` on every boot. And the capability is `[D]` while the reach is `[E]`: a
masquerade rule matches nothing until a route table sends traffic at it, and that route is created and
destroyed with the build session. So the standing change is exactly one attribute.

Predicted before the apply, from the code: turning it on the first time replaces the host, because the
rules live in `wg0.conf` which the user data writes and `user_data_replace_on_change = true`. Under §K's
rules that is routine, the `[P]` Elastic IP and host key survive, so no client `.conf` moves, and it is
not a lockout risk: `DenyControlPlaneOffVpn` pins the six persona sets to the Elastic IP and
`InfrastructureAccess` is not one of them, so the session running the apply is not the session being
interrupted. That is `slices.py`'s *"the day `InfrastructureAccess` joins the deny"*, still future, and
this is the first change that would have cared.

### Readings taken

- No preventive control requires the image push to cross the tunnel: a `grep` over all ten organization
  policy documents finds no `aws:SourceVpce`, `aws:SourceVpc` or `aws:SourceIp` condition anywhere.
- `t3.xlarge` = 0.1664 USD/h `us-west-2`, 0.2688 `sa-east-1` (ratio 1.62, the same every other `t3` row
  carries). Measured through `aws pricing get-products` rather than the bulk offer file, because the
  `AmazonEC2` region file is hundreds of megabytes. `PRICING.md` §0 now names that door and the one
  difference for somebody repeating it: it needs credentials.
- The build context does not fit in user data. A gzip+base64 of `images/` is ~27 KB against the 16 KB
  ceiling, measured, which is why `buildbox.py sync` exists and rides `ssm:SendCommand`, fenced the way
  `./aws/vpn.py --on-host` is.
- `SMUS.md`'s Bedrock cell still said a `PRICING.md` row was owed, six hours after that row was written.
  Corrected, and the cell now carries the two readings the rate table alone would hide.

### The applies, and the defect they found

Written after they ran. Three slices in Sandbox, in this order, every one re-planned to `No changes`
afterwards.

| Slice | Plan | Result |
|---|---|---|
| `sandbox/vpn/` | `2 to add, 1 to change, 2 to destroy` | The host was replaced, as predicted before the plan was taken: `user_data` *forces replacement*, `source_dest_check true -> false`, the EIP association replaced, the health alarm updated in place. `52.89.212.1` re-associated with the new instance, so no client `.conf` moved |
| `sandbox/foundation/` | `0 to add, 1 to change, 0 to destroy` | Not planned before the sitting (below). One ingress rule added to the `[P]` WireGuard security group |
| `sandbox/buildbox/` | `6 to add, 0 to change, 0 to destroy` | The host, its SG, its role and profile, and the one route |

The defect is Claude's, and it is Lesson 28: reach is an intersection, and two thirds of it were built.
The route sent the isolated tier's default at the WireGuard host, `vpc_nat_cidrs` gave that host the
masquerade rules, and the host's `[P]` security group still admitted UDP/51820 and nothing else, so every
forwarded packet was dropped on arrival, after the routing and the translation had both done their jobs.
The three pieces live in three slices, so no file written or read was wrong.

The symptom is not the symptom of a firewall. The buildbox came up, installed docker and git successfully
(those come from the AL2023 repository through the S3 gateway endpoint, which needs no route), and then
sat there until `buildbox.py up` gave up waiting for Session Manager. The console output ends with
`Post "https://ssm.us-west-2.amazonaws.com/": dial tcp … i/o timeout`. A dnf that works followed by an
SSM that times out reads as a broken mirror or a flaky agent. Two things already written made it a
ten-minute diagnosis: the first-boot script takes an egress reading and prints
`NO EGRESS - the route through the WireGuard host is not working`, and `buildbox.py`'s own failure message
says *"that is the route through the WireGuard host failing, nine times out of ten"*.

The fix is in `foundation/`, not in the `[E]` slice that wants it, for a mechanical reason: that security
group declares its rules inline, which makes them authoritative; a separate
`aws_vpc_security_group_ingress_rule` written by `buildbox/` would be silently removed by the next apply
of `foundation/` and show as perpetual drift until it was, INT-11's failure mode wearing a security
group. So the path sits at three lifetimes: the group `[P]`, the masquerade `[D]` with the host, the
route `[E]` with the session; the route stays the only thing that comes and goes. What is left standing
is a private range admitting a tier that is empty between sessions.

`VP-3` was checked: `./aws/vpn.py` reads `exactly one world-open rule` after the change, because the new
rule is a private range. All nine VP rows pass. Its second `VP-7` row states in the tool's own words what
this sitting reasoned about before the apply: `DenyControlPlaneOffVpn` is absent from
`InfrastructureAccess` by decision, which is why replacing the tunnel endpoint from the laptop is not a
lockout.

### The end-to-end reading

Taken over SSM after the fix:

```
public address this host leaves under:
52.89.212.1
docker:  Docker version 25.0.14
arch:    x86_64
disk:    /dev/nvme0n1p1  64G  2.5G  62G  4% /
```

`52.89.212.1` is the WireGuard host's Elastic IP. The build host is in a tier with no internet gateway, it
reaches the internet, and it leaves under the address of the one host in this design that is allowed to
face the world. `buildbox.py sync` also ran clean — 16 728 bytes of base64, 8 files, landed at
`/opt/awsds/images`.

### The rule description that cost a plan

The security group rule description I first wrote carried an apostrophe, and
`AuthorizeSecurityGroupIngress` rejects the whole call — at **plan** time, on a regex. The file I was
editing already said so, eight lines above the block I was adding to: *"A RULE DESCRIPTION CARRIES NO
APOSTROPHE … measured in Stage 3."* It cost one plan. No new lesson: the fact was recorded, in the right
place, and I did not read it.

### Files, commits, and what is owed

Two commits on `claude/stage-06-buildbox` in Recipe B's order — the module alone, then `wireguard-v0.4.0`
pushed and **confirmed on origin by `git ls-remote` against the local `rev-parse`** before the second. The
commit gate caught two things the runbook's §7 predicts and both were re-inits: `buildbox/`'s provider cache
disagreed with the sibling lock file I had copied in (6.61.0 cached, 6.60.0 locked), and `vpn/`'s
`.terraform/modules` still recorded `wireguard-v0.3.0`.

`make check` green, `checkov` 0 failed on both new trees, all three touched slices re-plan `No changes`,
`./aws/vpn.py` 0 FAILED.

Owed, and both are the user's: the `docker build` of the two images on this host — what the box exists for
and has not been done — and the push of the results into the Production ECR from an identity that may. The
buildbox is up and billing at 0.1664 USD/h as this is written; `./scripts/buildbox.py down` is the cure and
`status` is the reading.

### A follow-up the same day: the VPN-only requirement withdrawn

The user asked *"`buildbox.py ssm` works without me being on the VPN — is that expected?"* It is, and the
sentence I had written was wrong. `ssm start-session` goes laptop → the public SSM API → the channel the
agent holds open outbound; the security group never sees it. So *"reachable only with the tunnel up"* was
false for the one path anybody uses — and the slice README said so itself, two clauses after claiming the
opposite.

The same measurement found the half that decided the outcome. Asked what other ways in exist, the host
answered: `sshd` active on `0.0.0.0:22`, `ec2-instance-connect` installed, `AuthorizedKeysCommand` already
wired to it, and zero authorized keys. The ingress rule was not merely failing to gate the shell — it was
leaving port 22 reachable from the tunnel on a host one `key_name` away from a second way in that nothing
in this design asked for. A grant with no consumer is the shape a later convenience grows out of (Lesson 5,
from the side where the control is real but guards nothing). Two other paths were priced and reported:
**EC2 Instance Connect** would have worked today with no infrastructure change and would have required the
tunnel (ephemeral 60-second key, IAM-authenticated, but the SSH still has to reach a private IP); the
**serial console** is shut off org-wide, which the API states in its own words:
`SerialConsoleAccessEnabled: false`, `ManagedBy: declarative-policy`. That is Stage 1c step 7.8's
declarative policy exercised for the first time against something real.

The user's decision: **SSM only, and drop the VPN-only requirement — keep the egress one.** The ingress
rule was removed entirely rather than narrowed, `peer_cidr` left the slice's variables and `backend.py`'s
emission with it, and five documents stopped claiming a control that was not one. The security group now
has an empty ingress list, and the host registers `Online` with it that way.

A `description` change forces a security-group replacement, so this went out as `down` then `up` rather
than as an in-place edit fought through ordering. That is what the `[E]` layer is for, and it cost one
teardown.

The re-`up` found a defect in my own helper. `docker --version` taken the moment `up` returned came back
empty, with `systemctl is-active docker` saying `inactive` and the boot log mid-install: the SSM agent
registers while cloud-init is still running, so `up` had been reporting *"up. next: sync, ssm"* about the
agent while the toolchain was not there yet — one measurement standing in for another (Lesson 13). `up`
now waits for `docker` to be active and says which of the two it is waiting on.

Egress did not change. The build host still reaches the internet only through the WireGuard host, still
with no NAT gateway anywhere, and still leaves under `52.89.212.1`, re-measured after the rebuild.

`objectives.md` was not edited. The brief's *"All user access to the cloud infrastructure will be performed
through a VPN"* is untouched by this, because open question 17 already records the reading that covers it —
the objective is delivered for every persona, and the administrative credential is deliberately outside it.
This is that exemption being leaned on again, in a new place; the question exists to keep it visible.

Amended 2026-08-22: the clause *"delivered for every persona"* was sound about the surfaces this entry
reasons over and is false as a standing claim. That evening's off-VPN reading put a Data Scientist in
JupyterLab with the tunnel down: the objective is delivered for the private network and for the AWS
control plane, and **not** for the Unified Studio portal — the surface a persona works in. This entry's own
decision is untouched (SSM egress is unaffected, and the administrative exemption is still open question
17's). The amendment exists because the sentence is quotable out of its paragraph, and read that way it is
the kind of confident, undated, unmeasured claim about another surface that Lesson 37 names.

## 2026-08-21 — Step 1.3 ran: the association auto-accepts, the RAM permission is not one the plan could name, and a check failed because the step worked

### What was done in the console — **the user's hand, their words, verbatim**

- Login AWS Console as Infrastructure User -> Data Governance Account -> InfrastructureAccess -> Amazon DataZone -> View Domains -> `awsds-studio`.

- Account Associations -> Request Association. Added account numbers for `Sandbox-1 Account`, `Development Account` -> Request Association. Selected `AWS Organization-only RAM share` and `IAM users can access APIs only`.

- In `Account Associations` I can see account IDs for `Sandbox` and `Development`, both with RAM Policy `AWSRAMPermissionsAmazonDatazoneDomainExtendedServiceAccess`, with status `Associated`.

- Changing account to Sandbox Account 1 -> InfrastructureAccess -> Amazon DataZone. It's already associated with the domain. Same for Development Account.


### The readings — **Claude's hand, read-only, through `awsds-infra-{data,sandbox-1,dev}`**

The step asked for two, *"in the same sitting, because the invitation is short-lived"*. Both are answered,
and a third arrived that the step had pre-declared as a reading in case it happened.

**(a) Does a RAM invitation appear at all? No — zero, in both member accounts.**
`ram get-resource-share-invitations` returns an empty list in Sandbox and in Development. On the producer
side the baseline of four `LakeFormation-V4-*` shares is now **five**, the new one being
`DataZone-EXTENDED_ACCESS-dzd-d8yrvx1ko7im6o-ORG-ONLY`, `ACTIVE`, created 18:12 local. The name carries
the whole answer: `ORG-ONLY` is the share the user's *"AWS Organization-only RAM share"* choice produced,
and an organization-scoped share into an organization that has RAM sharing enabled (Stage 1d) raises no
invitation. **(b) follows from (a): there IS no accept step** — which is why the user found both member
accounts *"already associated"* rather than a request waiting. The 7-day expiry the V1 guide warns about
never starts running. Same shape as Stage 5's LF shares, and now measured for DataZone as well.

**(c) The RAM permission is not one of the two the step named, and neither of those exists.** RAM says
the share carries `AWSRAMPermissionsAmazonDatazoneDomainExtendedServiceAccess`, version 10, `ASSOCIATED`,
on `datazone:Domain` — read from `ram list-resource-share-permissions`, not from the console label.
`ram list-permissions --resource-type datazone:Domain` publishes **six**, and
`AWSRAMPermissionDataZoneDefault` / `AWSRAMPermissionDataZonePortalReadWrite` — the pair the step's table
named from the V1 user guide — are **not among them**. **That became Lesson 38** in the sitting that reviewed the plan against these findings: both were proper nouns quoted accurately out of prose, and one had already reached a Terraform module comment as load-bearing reasoning. What exists is a `...ExtendedServiceAccess` and a
`...ExtendedServiceWithPortalAccess` twin, plus the resource-type default
`AWSRAMDefaultPermissionAmazonDataZoneDomain`. **So the design's decision was honoured and its wording was
not**: the user's *"IAM users can access APIs only"* toggle is precisely the no-portal choice the step
demanded, expressed in the console's words rather than in the doc's.

**How much wider than the default it is, measured rather than feared.** The default carries **111**
actions and the one that landed **152** — a strict superset, nothing removed. The 41 extras are one
coherent family: notebooks, cells, cell runs, `StartCompute`/`StopCompute`, connections, plus
`GetDomainExecutionRoleCredentials` and `StartAccountBootstrapAction`. That is the **SMUS V2 workbench
surface**, which the V1-era default predates. The console did not over-grant by accident; it picked the
permission a V2 domain's members need.

**The step's sentence that this retires.** *"The member accounts need exactly one thing from this share,
`PutEnvironmentBlueprintConfiguration`"* is now known to be unachievable: RAM publishes nothing that
narrow for `datazone:Domain`, and the narrowest available is 111 actions deep and lacks the V2 half.
A share permission is a **ceiling**, and Lesson 28 is what keeps that from being alarming: reach is the
intersection of the RAM permission, the caller's IAM, and the SCPs. Measured on the IAM side — `datazone:`
appears in the persona sets **only** in `policies-approvers.tf`, as the approval verbs
(`AcceptSubscriptionRequest`, `Create`/`DeleteProjectMembership`, `Get*`/`List*`/`Search*`,
`Reject`/`RevokeSubscription`, the two `UpdateSubscription*`); `DataScientistAccess` names none at all.
On the SCP side, `DenyDataZoneEntirely` covers the **Workloads** OU in full and the Interactive OU carries
no `datazone:` deny, so in Sandbox and Development the constraint is IAM alone — and today no persona
reaches the wide half. **Recorded as a ceiling that widened, not as access that did.**

**(d) The functional proof, which no console label can give.**
`datazone list-environment-blueprint-configurations --domain-identifier dzd-d8yrvx1ko7im6o` **succeeds
from both member accounts** and returns `{"items": []}`. Before the association that call could not
succeed at all. Empty is the correct pre-1.4 state, and the *success* is the association working.

### The check that failed because the step succeeded

`./aws/studio.py` came back `2 check(s) FAILED` immediately after the association: `US-2`, *"DataZone
domain in awsds-infra-sandbox-1 — 1 domain(s) outside Data Governance"*, and the same in Development. It
was wrong, and the tell was that the failure arrived from the act that was supposed to work.

The domain visible in each member account is `dzd-d8yrvx1ko7im6o`, and its ARN names Data Governance, not
the local account, in all three accounts. There is one domain. INT-12's fallback did not happen and the 1c
root deny is holding.

The defect: `US-2` counted the rows `datazone list-domains` returns and treated any non-zero as *"a domain
was created here"*. The collection built a 4-tuple of `(id, name, version, status)` and discarded the ARN,
the only field that separates *visible* from *owned*. The premise held as long as nothing was shared; step
1.3 is the event that made it false — **Lesson 31**, arriving as a false FAIL instead of a false pass.

Fixed in the same sitting. The owner is split out of the ARN and kept as element 4; `US-2` now fails on a
domain owned by a member account, passes with *"sees the shared domain and owns none"* when the shared one
is the expected `dzd-*`, and fails distinctly if some other domain is shared in from a place nobody chose.
Section 2 of the report gained an **OWNER** column reading `self` / `shared in`, and its prose now says to
read that column rather than the row count. Two further messages follow the measurement rather than a
guess: `US-2`'s empty case distinguishes an account awaiting association from one that is never associated
(D28), and `US-3`'s note now points at 1.4 once it can see the shared domain, instead of continuing to ask
for a 1.3 that has already happened. Battery re-run: 0 FAILED.

### What was not done

No row was added to `backend.SMUS_ASSOCIATED`. It reads like the clerical half of 1.3 and it is the
trigger for the next two steps: it flips `blueprints_enabled` in both `sagemaker/` slices (1.4) and,
because it would then hold every member, `profiles_enabled` in `data-governance/governance/` (1.5). Both
slices already carry the gated resources, so the row puts an apply one command away — and that apply would
cross two gates this stage has open in writing: decision 1 is reopened, yet `category_one_blueprints`
already lists `EMRServerless` and would enable it, and `AmazonBedrockGenerativeAI`'s `PRICING.md` row is
owed before the 1.4 apply by the step's own text. The ordering is not encoded anywhere: the two
`sagemaker/` slices apply **before** `governance/`, because a project profile names blueprints that must
already be configured.

## 2026-08-21 — Steps 1.4 and 1.5 ran: the provider's contract, the probes that bracketed it, and a base variant the service refused to bundle

**Claude's hand throughout, under the user's authorizations given in the sitting**: *"pode fazer o
apply"* for the step 1.4/1.5 applies; *"Sim, pode fazer o teste sugerido"* for the two write probes;
and the reclassification below in the user's own words. Every AWS write in this entry is one of those
three. The plan-facing consequences are the stage file's findings 7-11 — this entry is what happened.

### 1.4, first attempt — the error contradicted a read

Recipe A on `sandbox/sagemaker/` (`sagemaker-prereqs-v0.2.0`): plan `12 to add`, apply — **all twelve
blueprint configurations failed**, each with

> waiter state transitioned to FAILED. StatusMessage: Managed Environment Blueprint with `<id>`
> doesn't exist.. ErrorCode: InvalidRequest

while `get-environment-blueprint`, same profile, same domain, same region, **answered for those exact
ids**. Nothing was created: re-plan read `12 to add` again and
`list-environment-blueprint-configurations` returned `{"items": []}`.

### The contract, measured and bracketed by authorized probes

The CFN page's `EnvironmentBlueprintIdentifier` is documented against **names** (*"only
`DefaultDataLake` and `DefaultDataWarehouse` are supported"* — V1-era names) with the resolved id in a
separate `EnvironmentBlueprintId` GetAtt; the awscc example passes the literal `"DefaultDataLake"`; and
the live type schema (`describe-type`) marks the identifier **createOnly + writeOnly**. The `aws`
provider's resource takes the id; the `awscc` one rides CloudFormation and takes the **name**. We fed it
ids, so the handler hunted for blueprints *named* like ids (Lesson 32).

Two probes, individually authorized, separated tool from world (Lesson 30): a plain-CLI
`put-environment-blueprint-configuration` for `Tooling` **with the id** — provisioning role, boundary,
two-subnet regional parameters — **succeeded**, was read back intact, and was deleted (`count: 0`); a
Cloud Control `create-resource` **with the name** `"Tooling"` returned `SUCCESS` with identifier
`dzd-d8yrvx1ko7im6o|4k186sfh08eqxc` — the name resolved to the id by the handler itself — and was
deleted the same way. The schema also showed `EnvironmentRolePermissionBoundary` is **write-only**:
boundary drift will never appear in a plan, so `US-8` is verification (v)'s sentinel.

### v0.2.2, and the fix cycle's scar

`sagemaker-prereqs-v0.2.2` passes the name, routed through the data source's `.name` so the roster guard
is a declared dependency (tflint had refused the dangling form). The cycle minted a stillborn
`sagemaker-prereqs-v0.2.1`: the tag was cut while commit 1 was still hook-blocked, the failure hidden
behind a piped exit code, so it landed on the previous `main` tip — v0.2.0 content under a v0.2.1 name.
Runbook §8 forbids moving tags; the version stepped forward and **nothing may ever reference v0.2.1**.
After the merge: `12 added` in Sandbox, `12 added` in Development, re-plan `No changes` in both, 12/12
carrying the boundary — and `get-data-lake-settings` byte-identical before and after in both members
(verification (xiv)'s enablement half: enabling touches no `DataLakeSettings`), the two-subnet parameters
accepted (verification (iii)'s first half).

### 1.5, first attempt — the service refused the bundle, and the user re-cut the roster

`data-governance/governance/` second apply (`profiles_enabled` computed true by `gen-tfvars.py` from
`SMUS_MEMBERS ⊆ SMUS_ASSOCIATED`): plan `2 to add, 0 to destroy`, account pinning verified per profile
against `sts` without printing ids. **Both profile creates failed**, DataZone 400:

> ToolingLite environment blueprint configuration must have deployment mode ON_CREATE.

Nothing was created. The domain's own descriptions settled what that means — `Tooling`: *"Creates
resources for the project, including IAM user role, security groups, Amazon Athena workgroup for
querying data, and Amazon SageMaker domain."*; `ToolingLite`: *"Create basic resources for SageMaker
Unified Studio project."* — a second **base** rather than a capability, the shape `SMUS.md`'s row had
flagged for reading before trusting. **The user's decision, verbatim: "Reclassifique ToolingLite como
Categoria 3."** Decision 5 re-cut 12/5/6 → 11/5/7; `sagemaker-prereqs-v0.2.3` moved all three copies
of the list; the member applies each read `0 to add, 0 to change, 1 to destroy` — **11 configurations
stand per member**.

### 1.5, second attempt — done

`2 added`: `experimentation` → Sandbox, `engineering` → Development. Read back by `get-project-profile`
(the list call omits configurations — Lesson 13's shape, so the get answered): 11 environment
configurations each, `Tooling` the only base, `ON_CREATE`, and the five locked parameters non-editable —
`sagemakerDomainNetworkType=VpcOnly`, `lifecycleManagement=true`, `maxIdleTimeoutInMinutes=120`,
`maxEbsVolumeSize=100`, `enableTrustedIdentityPropagationPermissions=false` — with
`idleTimeoutInMinutes=60` the one editable default. **Decision 2 is delivered as coded.**
`./aws/studio.py`: `0 checks FAILED` — `US-3` *"11 blueprint configuration(s) … all inside decision 5's
category 1"* in both members, `US-4` *"experimentation and engineering exist"*.

Left owed after this sitting: 1.7's portal reading (user), 5.0's image push (user), passes 3-5.

## 2026-08-22 — Step 1.7 ran and answered INT-16; the same click found project profiles nobody could instantiate, and `grants.tf` closed it

**Two hands, and the split matters for every claim below.** The portal readings are the **user's**,
in their browser, and are quoted verbatim. Everything else — the read-only AWS calls, the
documentation, the code, and the one apply — is **Claude's**, under the authorizations given in the
sitting: *"Pode sincronizar e preparar a próxima etapa do plano"*, then the association decision in
the user's own words, then *"Pode realizar o apply. Faça commit e abra um PR."* The stage file's
findings 12-13 are the plan-facing consequences; this entry is what happened.

### Before the portal — the push procedure, written from measurements

The sitting opened by synchronising after PR #30 and preparing step 5.0. Preparing it turned up three
things the repository did not say, and one it said wrongly.

The buildbox was absent (`./scripts/buildbox.py status`: *"absent (nothing billing)"*), so the clean
build of 2026-08-21 was gone with its volume. `images/README.md` and step 5.0 described the build and the
push in consecutive sentences that read as two sittings; they are **one session**, because the host is
`[E]` and holds nothing. That reading costs a full rebuild, and it is now stated in three places.

No identity in Sandbox can push. Both repository policies were read live: one statement each,
`AllowConsumerAccountsToPull`, granting the two Interactive accounts `BatchCheckLayerAvailability`,
`BatchGetImage`, `GetDownloadUrlForLayer`, `DescribeImages`. Nothing grants a push to anybody, and
nothing needs to — a same-account push is decided by the identity policy alone. So the push is a
Production principal's act and the credential has to travel to the build host as a 12-hour ECR
authorization token; the host's role stays without an `ecr:` permission.

The ceiling permits it and denies its mirror image. `awsds-org-scp-perimeter`'s
`DenyEcrPushOutsideOrganization` denies the four push verbs when `aws:ResourceOrgID` is *not* ours;
`awsds-org-rcp-perimeter`'s `EnforceOrgIdentitiesOnRegistry` denies `ecr:*` to principals outside the
organization. Neither sees an org identity pushing into an org registry.

The S3 gateway endpoint is not on the push path, checked because the Sandbox endpoint policy grants
`s3:GetObject`/`ListBucket` on `prod-us-west-2-starport-layer-bucket` and no `PutObject` — a shape that
reads like a gap until AWS's own page is read: `ecr.dkr` is the Docker Registry API and *"Docker client
commands such as `push` and `pull` use this endpoint"*, while S3 is what a container reaches to download
layers (documented minimum: `s3:GetObject`). The Sandbox VPC has no interface endpoint of any kind (the
`egress/` slice is `[E]` and down), so the upload leaves through the WireGuard `t3.nano` — the same path
the build already pulled the distribution in through, which is what makes it slow.

One more read, so the procedure's safety claim is a measurement: the account has no
`SSM-SessionManagerRunShell` document, so Session Manager runs on defaults and no session stream is
logged — `read -rs` keeps the token off the screen and out of history, and nothing else records it.

All of it became [`buildbox.md`](../plan/runbooks/buildbox.md) **§P**, with `images/README.md`, step 5.0
and two pass-table rows corrected to match. Step 5.0 itself did not run and is still owed.

### 1.7 — the user's reading, verbatim

Asked for the procedure, Claude gave three readings — a positive control (a console call off VPN,
which must be denied), the portal off VPN, and the portal on VPN — because *"the portal opened"*
alone cannot distinguish a portal that is ungated from a deny that is not firing (Lesson 24). The
user took the second and third:

> o portal abriu normalmente com o túnel desligado, IP `<their carrier's address>`. Consegui logar
> com o sso user sandbox. Aparece opção para criar projeto novo, com perfil `engineering` ou
> `experimentation`. Porém, ao clicar em `Criar projeto` aparece a mensagem `User is not permitted to
> perform operation: CreateProject`. Habilitando VPN, IP `52.89.212.1`, e executando o mesmo
> procedimento, o resultado é exatamente o mesmo.

The carrier address is not written down here. It locates a person, and the measurement is the
*inequality* — that it was not the Elastic IP — not the literal.

Two things were then verified rather than assumed, because the reading is worthless without them.
`52.89.212.1` is the Sandbox WireGuard Elastic IP (`describe-addresses`, tagged `awsds-sandbox-vpn`,
attached to the running host), so the second leg exited through the perimeter and the tunnel was full
rather than split. And the identity was a persona: the domain holds one `ACTIVATED` SSO user profile, and
that IdC principal is assigned — by group — to `DataScientistAccess` in Sandbox and Development and
`DataScientistProdAccess` in Production, both of which carry `DenyControlPlaneOffVpn`.

**INT-16 is answered, and the answer is its fallback (ii).** A `Deny *` on `*` would have refused the
`datazone:` reads that enumerated those two profiles from outside the perimeter; it did not, so it does
not reach the portal's session. What the control delivers is what `policies-shared.tf` already refused to
overclaim — VPN-only APIs and console, not a VPN-only portal.

One cheap leg is still missing: the positive control was not taken in the same sitting, so the
attribution rests on the deny being in those two sets by code plus the read-back of 2026-08-20, rather
than on a same-minute contrast.

### The second half of the same click

`User is not permitted to perform operation: CreateProject` — identical with the tunnel up and down,
which is the contrast that ruled the network out from inside the user's own observation. The locating
reads followed, all read-only through `awsds-infra-data`:

- `list-policy-grants` on the root domain unit: **empty list** for `CREATE_PROJECT` *and* for
  `CREATE_PROJECT_FROM_PROJECT_PROFILE`;
- `list-entity-owners` on the same unit: **one owner**, the group profile whose `rolePrincipalArn` is
  the `InfrastructureAccess` role that created the domain.

Creating a project from a profile is an **authorization**, not a property of the profile — listing them
is a read and needs neither — so the design had one principal able to create a project and it was the one
that runs Terraform. Pass 3 was blocked before it began, and nothing in the stage would have said so:
step 2.4 says *"user provisions one throwaway project per profile"* and no step created the
authorization. `docs/SMUS.md` had carried the facet (*"which users/groups may create projects from it"*)
since it was written; it never became a step.

Checked before being called a gap (Lesson 8): `AWS::DataZone::PolicyGrant` is in the CloudFormation
registry, and `awscc_datazone_policy_grant` is present in the pinned awscc 1.98.0 binary — the same
provider the slice already loads. The schema also settled the grain question: `Principal` accepts a
`Group`, the detail of `CREATE_PROJECT_FROM_PROJECT_PROFILE` takes a `ProjectProfiles` list, and every
field is `createOnly`.

### The user's decision, and what got asked before it

Asked what differs between the two profiles today, the answer was measured rather than recalled: field by
field, the two are identical in all eleven environment configurations — same blueprint ids, same order,
same deployment modes, same Tooling parameters — and the only divergent field is `awsAccountId`, Sandbox
against Development. The names promise a difference of *kind* (D21) and today deliver a difference of
*place*.

That reframed the grant: choosing who may create from `engineering` is choosing who may work
interactively **in Development**, which is the open half of D21. The user's decision, verbatim:

> Vamos de `CREATE_PROJECT_FROM_PROJECT_PROFILE`. `experimentation` fica com data scientists,
> `engineering` para deployment manager. Registre esta associação no `SMUS.md`.

Written up with the two halves distinguished — `experimentation` a standing right, `engineering` the
**instrument** of D21's open question, whose removal would be the expected outcome if that question
closes against the interactive surface.

### The code, and the apply

The association became a column on the profile's own row in the slice's `locals.tf` rather than a second
structure beside it, so a profile cannot end up pinned to one account while its grant names another
(Lesson 33). `grants.tf` iterates that map. Two supporting pieces: a third read-only provider alias,
`aws.identity`, because Identity Center is delegated to the Identity account and the directory cannot be
read from Data Governance at all; and `identity_profile` emitted from `scripts/tfhygiene/backend.py`, so
no profile literal sits in a `.tf` file. The group names are the decision and live in `locals.tf`; the
ids are resolved from `DisplayName` on every plan, which also turns a renamed or deleted group into a
readable plan failure (Lesson 38).

Recipe A, as `awsds-infra-data`: plan `2 to add` → apply `2 added` → re-plan `No changes`.

One named risk did not materialise. Both groups show `status: None` in `search-group-profiles` — no
DataZone group profile has been created for either — and the grant was expected to possibly refuse an
unmaterialised group; the fallback, `awscc_datazone_group_profile`, had been confirmed present in the
pinned provider before the apply. The service accepted the IdC group id directly.

Read back through the API rather than off Terraform's state: `list-policy-grants` now returns two grants,
`includeChildDomainUnits` false in both, and the pairing is the decided one — the deployment-managers
group against the `engineering` profile id, the data-scientists group against `experimentation`.
`./aws/studio.py`: `0 checks FAILED`.

No new `US-` check was added for this control, and none is needed: unlike the environment-role boundary,
a policy grant is readable, so Terraform's own plan is the drift sentinel — a grant removed by hand comes
back as `1 to add`.

### Files, and what is owed

Touched: `docs/plan/runbooks/buildbox.md` (§P, new), `images/README.md`, `docs/SMUS.md` (the
installed-profiles table gains a fourth column, plus the new subsection the user asked for),
`docs/plan/stages/stage-06a-unified-studio.md` (findings 12-13, step 2.4's prerequisite, step 5.0, the
owed table, two pass rows), `docs/plan/integrations.md` (INT-16 answered), `docs/REFERENCES.md`,
`CLAUDE.md`, and the governance slice — `grants.tf` (new), `locals.tf`, `data.tf`, `providers.tf`,
`variables.tf`, `outputs.tf`, plus `scripts/tfhygiene/backend.py`.

Owed after this sitting: step 5.0's build and push, one buildbox session (§P); INT-16's missing positive
control; and then pass 3, which the grants have unblocked, and whose projects are now provisioned by each
profile's persona rather than by the infrastructure identity.

---

## 2026-08-22 — Step 5.0's build ran: both images clean, and the tag convention the first push will spend

**Two hands, and the split is the point of the entry.** The user brought the buildbox up and gave the
authorization — *"O buildbox está ativo. Pode fazer o passo 5.0?"* — and the **tag convention below is
their decision**. Everything else is **Claude's**: the readings, the build, and the doc changes.
**The push is not in this entry.** It had not run when this was written; it is the user's, §P
literal, on the host this build left standing.

### Why the sitting happened

It opened as a plan question — which pending Stage 6 verification uses the buildbox — and the answer is
**verification (x)**, the only one whose step column names 5.0: its build-time half is the
activity-monitor assertion, its firing half is 8.1. The user then asked for the step itself.

### The state the host was found in, before anything was built

`./scripts/buildbox.py status`: the buildbox running and `Online` in Session Manager (agent 3.3.4624.0),
the WireGuard host running, no probe instance.

Four readings, taken rather than assumed:

- **Both ECR repositories exist and are empty.** `IMMUTABLE`, KMS-encrypted, scan-on-push, and
  `describe-images` returns nothing in either — no tag has been spent, so pass 0 is applied and the
  first push is still free to choose its convention.
- **The build context was already on the host and is the repository's.** `/opt/awsds/images` was
  compared file by file against `images/` — eight files, every md5 identical — so no `sync` was needed
  and there is no question about *what* was built. `images/` is clean in git.
- **The host was clean**: no images, no containers, no build cache, 62 GiB free of 64.
- **The egress path is the designed one**: `curl` from inside the box returns the WireGuard host's
  Elastic IP, and that instance carries `SourceDestCheck: false`. The `[E]` route, the `[D]` masquerade
  and the `[P]` security-group rule were doing their jobs at once, the intersection `buildbox.md` §C says
  is easy to get wrong.

### The mechanism, and where it deviates from the runbook

§P's build is typed into an interactive `ssm start-session`; Claude cannot hold a TTY, so the build was
driven by **`ssm send-command`** — the same write API `buildbox.py sync` and `vpn.py --on-host` are
fenced behind, under this sitting's authorization — and launched detached under `systemd-run`, logging to
`/var/log/awsds-build.log`, so a twenty-minute build does not depend on the invocation that started it.
Progress was polled with short Run Commands.

Nothing about the push was sent this way. Run Command parameters stay readable from the command history
for weeks, so relaying an ECR authorization token through it would put a 12-hour credential exactly where
§P's `read -rs` exists to keep it out of. The runbook's procedure is unchanged and the push stays the
user's act.

### The build

`base` `exit=0` at 04:17:21Z, about 4m45s. `dev-env` `exit=0` at 04:27:35Z, `BUILD DONE rc=0` — roughly
fifteen minutes end to end. `base` 12.1 GB and `dev-env` 17.5 GB by `docker images`, which counts shared
layers twice: `docker system df` de-duplicates them to **17.46 GB**, and the root volume went to 19 GiB
of 64.

### What the images were asked, rather than assumed

- **The activity-monitor assertion passed with a name and a version**, the half of verification (x) that
  lives at 5.0: *"== searching the base for the activity-monitor extension =="* then
  `jupyter-activity-monitor-extension 0.3.2 pyhd8ed1ab_1 conda-forge`. The distribution still ships it,
  so nothing was installed over it. This does not answer (x) — that idle shutdown *fires* is 8.1's
  measurement; what is closed here is the failure mode where the base quietly stops carrying the
  extension and the discovery arrives as an app billing overnight.
- **The BYOI entrypoint rule holds**: `Entrypoint=["/usr/local/bin/_entrypoint.sh"]`,
  `Cmd=["/bin/bash"]`, `User=sagemaker-user`, `WorkingDir=/home/sagemaker-user` — the distribution's
  own, inherited, neither `Dockerfile` having set one. Read from `docker inspect` and exercised by a
  `docker run --rm`, which is the same proof from the other side.
- **The CA layer is empty and says so**: *"CA roots found in the build context: 0 (expected 0)"* —
  D36 §3 as amended. Stage 7 step 2.6 fills the blank rather than editing a build.
- **The ancestor is recorded in the image**:
  `org.opencontainers.image.base.name=public.ecr.aws/sagemaker/sagemaker-distribution:4.3.0-cpu`
  with `base.digest=sha256:7f5d9c64684cebd53f65173c1f41d7bfe68419e5de9d0f55c4c25910a92f5f2c`.
- **The runtimes, from `/opt/awsds-runtimes.txt` inside the image**: Python 3.12.13, uv 0.12.5,
  Julia 1.12.7, R 4.5.3 (2026-03-11), rustc 1.98.0. One thing that file does not carry: it records
  `base image : awsds/base:local`, the build-time reference, not the ECR tag the image is given
  afterwards. The image cannot be asked what it was published as; only the digest chain can.

### The tag convention — the user's decision, and the corrections on the way to it

The tag had to be settled before the push because both repositories are `IMMUTABLE`: it is spent on
first landing, and Stage 8 step 1's pipeline inherits whatever the first push writes.

The user's requirement is the **flavour** axis — a project wanting GPUs, one wanting Spark libraries, and
one wanting neither are three runtimes — and their first proposal was `dev-env-default-v0.1.0`. Two
corrections were needed before it became the rule:

1. **The two repositories are not "production" and "development".** Both live in the Production account:
   `production/registry/ecr.tf` builds them as `awsds-${var.env}-ecr-*` with `env = prod`, and the
   consumer accounts hold a *pull*. The axis between them is ancestor (`base`, D17) versus BYOI runtime
   (`dev-env`), not environment.
2. **The repository already is the name**, so `dev-env-…` inside the tag spends it twice in every
   pipeline line that ever references it.

Decided: **`<flavour>-v<major>.<minor>.<patch>`**, the same number in both repositories, with
`default-v0.1.0` first. The flavour axis reaches `base` too, because a GPU `dev-env` needs a GPU
ancestor; naming the plain one `default` from the start stops `v0.1.0` from coming to mean *the CPU one*.

One of Claude's arguments was checked instead of asserted, which changed it. Flavour-first was offered on
the claim that a lifecycle policy can only select tags by prefix; the page says `tagPrefixList` does
match a prefix only, but `tagPatternList` takes up to four `*` wildcards, would match `*-gpu` just as
well, and is the one AWS calls best practice. So flavour-first is convenience and grouping rather than
capability, and `docs/SMUS.md` says that rather than the stronger claim. The same read turned up the trap
for whoever writes the first policy: the two selectors are mutually exclusive in a rule, and multiple
entries are an **AND**.

### Files, and what is owed

Touched, all documentation — no Terraform, no apply, and the only AWS writes were the Run Commands that
drove the build: `docs/SMUS.md` (new section, *Custom images (BYOI) — and how they are named*),
`docs/REFERENCES.md` (the ECR lifecycle-policy page, with the three sentences the argument rests on),
`images/README.md` (a pointer, so the convention has one copy and it is not there), and `CLAUDE.md`'s
routing row. `make check` OK; `./scripts/check-identifiers.py` OK.

Owed: the push — `default-v0.1.0` into both repositories, §P, on this host while it is still up, because
build and push are one session and a `down` in between costs the fifteen minutes again. The host bills
0.1664 USD/h meanwhile. Both digests belong in this entry once they exist; then pass 3, and 5.1's
cross-account pull question (INT-01/INT-17, verification (vi)).

---

## 2026-08-22 — Step 5.0 closed: the push ran, both tags spent, and `default-v0.1.0` exists in the registry

**Two hands, and the order tells them apart.** The section immediately below is the **user's** — the
procedure as they ran it, their commands and their pasted output, verbatim. The readings under
*"After the push"* are **Claude's**, read-only through `awsds-infra-prod` and `awsds-infra-sandbox-1`,
on the user's request to *"fazer as verificações pendentes"*. **Substitution, declared once for the
whole entry: `<Production Account>` replaces that account's twelve-digit id wherever it appeared in a
registry URI.** Nothing else in the pasted output is touched.

### The push — the user's hand, verbatim

- Let's test pushing to ECR. Login as infrastructure user on laptop.

```

$ aws ecr describe-repositories --profile awsds-infra-prod --region us-west-2 --query 'repositories[0].repositoryUri' --output text | cut -d/ -f1

<Production Account>.dkr.ecr.us-west-2.amazonaws.com/awsds-prod-ecr-dev-env     <Production Account>.dkr.ecr.us-west-2.amazonaws.com/awsds-prod-ecr-base
```

> **Claude's note, not a correction to the evidence:** the output above is the **two full repository
> URIs**, which is what `--query 'repositories[].repositoryUri'` returns — not what the command line
> above it produces, since `repositories[0]` plus `cut -d/ -f1` yields the bare host on one line. Both
> commands were offered in the same sitting and the paste pairs one with the other's output. The value
> actually used is the next block's, and it is the right one.

- read the session token:

```
$ aws ecr get-login-password --profile awsds-infra-prod --region us-west-2

(output ommited)
```

- starting ssm session:

```
./scripts/buildbox.py ssm
```

- Define registry url:

```
REGISTRY=<Production Account>.dkr.ecr.us-west-2.amazonaws.com
```

- put token on variable:

```
read -rs ECR_TOKEN
```

- login:

```
echo "$ECR_TOKEN" | sudo docker login --username AWS --password-stdin "$REGISTRY" && unset ECR_TOKEN

WARNING! Your password will be stored unencrypted in /root/.docker/config.json.
Configure a credential helper to remove this warning. See
https://docs.docker.com/engine/reference/commandline/login/#credentials-store

Login Succeeded

sudo docker tag awsds/base:local "$REGISTRY/awsds-prod-ecr-base:default-v0.1.0" && sudo docker tag awsds/dev-env:local "$REGISTRY/awsds-prod-ecr-dev-env:default-v0.1.0"

sudo docker push "$REGISTRY/awsds-prod-ecr-base:default-v0.1.0"
sudo docker push "$REGISTRY/awsds-prod-ecr-dev-env:default-v0.1.0"
sudo docker logout "$REGISTRY"
```

The warning in that paste is why the procedure ends with `logout`. `docker login` writes the token to
`/root/.docker/config.json` in clear; the host is `[E]` and takes it to the grave either way, but
`logout` makes that a choice rather than a dependency on the teardown happening.

### After the push — Claude's readings, read-only

Both tags landed and are now spent (both repositories are `IMMUTABLE`, so a re-push under either is
refused from here on):

| Repository | Tag | Digest | Stored | Pushed (UTC) |
|---|---|---|---|---|
| `awsds-prod-ecr-base` | `default-v0.1.0` | `sha256:6c53def4fb30acbfff112e8c85c454019d96ca5a256eba563b455d21aeec5b3a` | 3,959,751,035 B | 05:21:51 |
| `awsds-prod-ecr-dev-env` | `default-v0.1.0` | `sha256:76d9b5e8b6b9ada94ba52ae27a8e9a43ba37e7196d0de46f5859cd2325cd3e56` | 5,648,737,291 B | 05:30:34 |

The stored sizes are the compressed ones, which confirms §P's warning from the other side: 12.1 GB and
17.5 GB uncompressed on the buildbox became 3.96 GB and 5.65 GB in ECR — and `dev-env` carries its own
copy of `base`'s layers, because ECR stores layers per repository. Two uploads, not one deduplicated
push.

Scan-on-push ran, and the first reading of it was a trap. `describe-images` returns no scan field at all
for these images — not `IN_PROGRESS`, not null-because-pending: the key is absent from the response —
while `describe-image-scan-findings` answers `COMPLETE` for both. A check written where a reader would
naturally look would report *"never scanned"* on a scanned image, and would report the same thing if
scanning were genuinely off (Lesson 13). `./aws/supplychain.py` does not fall into it: it measures the
configuration (`BASIC (no rules)`, the legacy per-repository `scanOnPush: True`) and its own comment
already names `DescribeImageScanFindings` as what the Stage 8 gate must call.

The findings counts are identical in the two images, which matters more than the numbers:

```
base     COMPLETE 05:23:55Z   CRITICAL 30  HIGH 430  MEDIUM 514  LOW 3  UNDEFINED 7
dev-env  COMPLETE 05:34:30Z   CRITICAL 30  HIGH 430  MEDIUM 514  LOW 3  UNDEFINED 7
```

`dev-env` is `base` plus Julia, R and Rust, and it contributed zero findings: **basic scanning reads OS
packages only**, so it is blind to the three ecosystems this image exists to add, and to the conda
environment the Python stack lives in. That is Stage 7 decision 2's input, measured rather than argued —
the counts themselves are the SageMaker Distribution's inherited debt (the sampled MEDIUM was a Linux
kernel CVE, which a container cannot exercise against the host's kernel), so the number to watch after an
ENHANCED upgrade is not this one.

The consumer side answered for the first time against a real image. `./aws/supplychain.py`:
`0 checks FAILED`, `SC-4` both repositories `IMMUTABLE`, and `SC-7` *"ECR cross-account read from
`awsds-infra-sandbox-1`: ok (1 image(s) visible)"* — the first exercise of `AllowConsumerAccountsToPull`
with something behind it. This is visibility, not a pull: `DescribeImages` is one of that statement's
four actions, and whether the layers come down cross-account is 5.1's question (INT-01/INT-17,
verification (vi)).

One correction to a document written earlier in the same sitting, caught by the tool. `docs/SMUS.md`'s
new tag section said the lifecycle policy was still to be written; `supplychain.py` reports
`LIFECYCLE: yes` on both repositories, and `terraform-modules/ecr-repo` does build one — read back live:
untagged expire at 14 days, tagged kept to the most recent 30, selected with `tagPatternList = ["*"]`.
The first draft had grepped the live slice and not the module that builds it. The argument survives and
gets sharper: rule 2 counts every flavour together, so the day a `gpu-` image exists a burst of
`default-` pushes evicts it, and rule 2 has to be split per flavour — which is what the flavour segment
makes expressible. `docs/SMUS.md` now says this.

### What this closes, and what it leaves

Step 5.0 is done — build and push, one buildbox session, as §P requires. Pass 1 has no unfinished step
left, and pass 3 is unblocked (its other predecessor, the `grants.tf` apply, closed in the previous
entry).

The buildbox was still `running` when this was written, at 0.1664 USD/h, with its images now redundant —
everything worth keeping is in ECR. `./scripts/buildbox.py down` is the user's call and the only thing
standing between this sitting and 0 USD/h in Sandbox.

Owed next: **5.1** — image, image version, app image config, and the domain's `CustomImages`, which is
where the cross-account pull is answered rather than assumed.

## 2026-08-22 — Step 1.7's missing leg: the console contrast

**Two hands.** The readings below are the **user's** — the browser, both directions, one sitting, on a
procedure Claude wrote. The probe design and the readings *against the provisioned policy documents*
are **Claude's**, offline. **Substitution, declared once for the whole entry: `<Sandbox Account 1>`
replaces that account's twelve-digit id, and `<data scientist user>` the e-mail inside the ARN** — the
id resolved against `awsds-infra-sandbox-1`, not guessed. Nothing else in the pasted output is touched.

### What was missing

The 1.7 sitting's entry — *"Step 1.7 ran and answered INT-16…"* — answered INT-16: the portal opened off
the tunnel and enumerated both project profiles. But the attribution rested on the deny being in those
six sets by code, plus the 2026-08-20 read-back. A deny that was simply not in effect that afternoon
would have produced an identical portal reading, and nothing in the observation separated the two.
Lesson 24: what separates them is a different **channel**, never a better reading of the same one.

### The probe, and why this action

`logs:DescribeLogGroups`, from the AWS console, **`us-west-2`**, **Sandbox** under
**`DataScientistAccess`**. Chosen because it is granted on `*` through the `CloudWatchLogsReadOnlyAccess`
attachment (`permission-sets.tf`), so the on-VPN half is guaranteed to succeed — an action denied on
both sides measures nothing (Lesson 13). Athena was deliberately not used: its denial names no policy
(`EXC-03`).

### The reading — the user's hand

**Off VPN.** SageMaker (the portal) worked normally. CloudWatch:

```
This IAM user does not have permission to view Log Groups in this account.
User: arn:aws:sts::<Sandbox Account 1>:assumed-role/AWSReservedSSO_DataScientistAccess_37932702010107f8/<data scientist user> is not authorized to perform: logs:DescribeLogGroups on resource: arn:aws:logs:us-west-2:<Sandbox Account 1>:log-group::log-stream: with an explicit deny in an identity-based policy
```

**On VPN.** SageMaker and CloudWatch both worked, no errors.

### Claude's readings, offline, against the documents that were provisioned

The wording names the statement, and only one statement is left. *Identity-based* excludes an SCP (which
says *"service control policy"*) and a boundary (*"permissions boundary"*), so the deny is in the set's
own documents. Of those:

| Document | What its denies reach |
|---|---|
| `shared_denies` | `iam:`, `awsds-*-tfstate`, the public-access family, `ec2:` |
| `data_scientist` | one deny, `DenyLakeFormationAdministration` — `lakeformation:` only |
| the `sagemaker-denies` module | `sagemaker:` only |
| `control_plane_vpn` | **`DenyControlPlaneOffVpn` — `Deny *` on `*`** |

`DenyEveryWrite` and `DenyProductionControlPlane` sit in the same file but belong to the
`data_scientist_staging` and `data_scientist_prod` documents, and the session was Sandbox. Nothing but
**`DenyControlPlaneOffVpn`** can produce an explicit deny on `logs:` for that principal.

Two things came out of the message itself rather than out of the operator's report. The principal reads
`AWSReservedSSO_DataScientistAccess_…`, so the session was the persona set — measured, where the previous
entry inferred it from the domain holding a single `ACTIVATED` SSO user profile. And the resource ARN
reads `us-west-2`, so Stage 4 verification (iv)'s wrong-Region trap — a console opened elsewhere, meeting
the OU ceiling, naming the wrong policy — is ruled out from inside the observation instead of from a
report about the Region selector.

The probe turned out not to be new. Stage 4 step 8.3's pair ran `aws logs describe-log-groups` off the
tunnel on 2026-08-17, against the same role, and got the IAM sentence byte for byte
(`log-stage-04-vpn.md`, reading 1). That was the CLI channel on its own day, and INT-16 needed the
console channel inside the portal's sitting, so the agreement across five days, two channels and two
sittings is a consistency neither reading gives alone. It also settles Stage 4 verification (iv)'s
residual, which asked for an action chosen for producing the canonical wording and conceded that
`logs:DescribeLogGroups` qualified by luck: the console wraps but does not rewrite — its own
`This IAM user does not have permission…` line, then the IAM sentence intact.

### What this closes

Step 1.7 is fully attributed; nothing measurable is left in it. Written up in
`stage-06a-unified-studio.md` (finding 12 and the owed table), `integrations.md` (INT-16), `README.md`
(the third role of the VPN, which stopped saying *unverified*), `CLAUDE.md`, the `policies-shared.tf`
comment that had refused to overclaim — and `stage-04-vpn.md`, whose `Proves` row, `UNVERIFIED` diagram
label and the paragraph written for a negative INT-16 now describe one.

Owed next: the `README.md` decision — item 3 stated as bounded, or INT-16 fallback (i) adopted. The stage
file carries the input that decides it.

---

## 2026-08-22 — The plan read back against the session: where the two disagreed, and the paid upgrade that never closes the gap

**Claude's hand throughout, under four requests in this sitting** — *"Verifique se todas as suas
alterações estão no arquivo. Verifique necessidade de revisar algum aspecto do plano com base no que
encontramos nesta sessão"*, then *"aplique 1-4 e 7"*, *"propague o padrão que decidimos neste estágio,
`<flavour>-v<semver>`, para o restante do plano"*, then *"escreva (a)+(c)"*. **No AWS write and no
apply**: this sitting is documentation and two web reads. Where a choice was the user's it is marked.

### The two readings it opened with

The buildbox reads `absent (nothing billing)` — `buildbox.py down` ran, and the Sandbox `[E]` layer is
back to nothing. The previous sitting's three files are all in `HEAD`: the `docs/SMUS.md` section with
its lifecycle correction, this log's fifteenth entry with the account id redacted, and the index cell.

### What the review found

Seven places. Four were stale prose — the file asserting something the session had already falsified —
one was an unrecorded answer, and two were decisions that no reading could settle:

| # | What | Fate |
|---|---|---|
| 1 | the owed table still said `grants.tf` was **NOT applied**, five days after the apply | **the user had already fixed it**, in `d7a6fc0`, while this review was being written |
| 2 | step 5.0 owed in two tables | struck, with tags and digests |
| 3 | the Status row still owed 5.0 and 1.7 | passes 0-2 now span **two dates and four sittings** |
| 4 | verification (x) had an answer nobody wrote down | recorded — **and fenced to its 5.0 half** |
| 5 | Stage 8 tags `<tag>-<short-sha>`; the convention is `<flavour>-v<semver>` | propagated on the user's instruction — below |
| 6 | Julia, R and Rust are scanned by nothing | the user asked what the question was; measured, then written as (a)+(c) |
| 7 | Stage 7 step 2.6 named no tag; the lifecycle trigger had no receiving end | both given one |

Item 1 is not about ECR. Two hands were editing `stage-06a-unified-studio.md` in the same minutes: the
first edit was refused with *"File has been modified since read"*, and the re-read showed the row already
corrected plus a new owed row that had not existed a moment earlier. Nothing was lost, because the tool
refuses to write over a file it has not seen — the same guarantee the two-commit module rule buys for
Terraform, applied to prose.

### The propagation, and the thing it uncovered

The user's instruction was to carry `<flavour>-v<semver>` into the rest of the plan. It changes shape
once, and the three rows are now a table in `docs/SMUS.md` — hand builds bare (`default-v0.1.0`,
`default-v0.2.0` at Stage 7 step 2.6), pipeline builds with `-<short-sha>` (Stage 8 step 1.1), and
application images with no flavour at all (`v<semver>-<short-sha>`), because the flavour axis is about
*runtimes* branching and an application does not branch that way. That last row is written as a decision
so the absence is not read later as an oversight.

The propagation found something no one was looking for. GitLab's protected-tag pattern for `dev-env/` is
`v*` in Stage 8 step 1.0, and `v*` does not match `default-v0.2.0`. Stage 7 step 3.3's recorded answer
makes the protected tag the whole of the CE authorization for the release gate, so the pattern left alone
would silently unprotect every release of that repository while the settings page still read as
protected: creating an unprotected tag simply succeeds. Corrected to `*-v*`, with the instruction to
verify by attempting a tag creation as a Developer rather than by re-reading the pattern — a control that
cannot be confirmed by looking at its own configuration (Lesson 5).

### Item 6 — the question could not be framed until something was measured

The user asked what the decision actually was. The framing needed one fact that no file in this
repository had: **Amazon Inspector's supported languages for ECR images are C#, Go, Java, JavaScript,
PHP, Python, Ruby and Rust — Julia and R are on no list at any price** (read 2026-08-22, both pages in
`REFERENCES.md`). That turns the previous sitting's measurement — `base` and `dev-env` scanning to
identical counts, so the three added ecosystems produced zero findings — from a cost question into a
permanent one, because Stage 7 decision 2 had deferred the language half to Stage 11 step 4 against a
real bill, and no bill buys Julia or R.

The user chose **(a) accept, with the control named** and **(c) re-frame the deferral**, declining the
optional `cargo audit`. Written to four places, split between where the acceptance lives and where
someone trips over it: the acceptance is one row in
[`institutional-delta.md`](../plan/institutional-delta.md) (*"Vulnerability scanning of what the
notebook image actually contains"*), with its price and its revision trigger — a second data scientist,
or the first Julia/R package from outside a registry the steward reads; `images/README.md` says that for
two of its four manifest rows the merge-request review is the control, and what that review structurally
cannot see; Stage 8 step 1.4's *"the two compose"* is corrected to OS + Python and no further, with *do
not close this by enabling enhanced scanning*; and Stage 7 decision 2 keeps its recommendation while
losing the implication that waiting eventually covers everything. Lesson 34 is why it is four places and
not one: an acceptance recorded only in the decision that deferred it never reaches the hand that writes
the gate.

### Files, and what is owed

Touched: `docs/plan/stages/stage-06a-unified-studio.md` (the two 5.0 rows, the Status row, verification
(x)), `docs/plan/stages/stage-07-gitlab-runners-ecr.md` (2.6's tag, decision 2 re-framed),
`docs/plan/stages/stage-08-cicd-pipelines.md` (1.0's pattern, 1.1's tag, 2.1's deliberate difference,
1.4's correction), `docs/SMUS.md` (the hand-off table), `docs/plan/institutional-delta.md` (the new
row), `images/README.md`, `docs/REFERENCES.md` (both Inspector pages), and
`terraform-modules/ecr-repo/main.tf` — a **comment-only** revision trigger for the day a second flavour
shares a repository with the first, which therefore reaches consumers on the next tag bump and needs no
caller change today.

`make check` **OK**, `./scripts/check-identifiers.py` **OK**, the module `validate` clean; `check-docs`
unchanged at its four pre-existing pre-Stage-2 prose failures, none of them in these files.

Owed: nothing from this sitting but the commit. The stage's own next move is **pass 3**.

---

## 2026-08-22 — Pass 3's first project succeeds, and the boundary is read off the first real role

*Claude's hand throughout, at the user's request in the same sitting. Every portal and console reading
quoted below is the user's, verbatim (two are in Portuguese — the user's chat language; the log stays
English around them). Redactions declared once: the member account id inside one quoted KMS error is
`<member-account>`; no other identifier in this entry is an account id or an e-mail.*

### The shape of the sitting

One data scientist clicked "create project" (`experimentation` profile, Sandbox 1) five times across one
long day, and the attempts produced seven findings, each a layer deeper than the last: three
authorization layers, two wizard fields, two service-role defects, one template enum. Every round ran the
same loop: the user pastes the portal's error → measurement → a Terraform fix → a user-authorized apply
(and twice a user-authorized CLI `put`) → the user retries. The detailed engineering record is the stage
file's owed table (six struck rows); what follows is what was done by hand in AWS, with the readings that
drove it.

| attempt | died on (user's paste, trimmed) | root cause → fix |
|---|---|---|
| 1 | `Caller is not authorized to create environment using blueprintId 4k186sfh08eqxc` | all 22 blueprint configurations carried **zero** `CREATE_ENVIRONMENT_FROM_BLUEPRINT` grants → `sagemaker-prereqs-v0.3.0` (`grants.tf`, 11 per member; entity id is the undocumented `<member-account>:<blueprint-id>`) |
| 2 | `Manage Access Role Arn for environment blueprint id 4k186sfh08eqxc not defined` — on deploy **and on the stuck project's delete** | Tooling alone passed a null manage-access role → `v0.3.1` removes the conditional; the apply hit `NotUpdatableException`, so the remote was reconciled by the first user-authorized full-object `put-environment-blueprint-configuration`, per member |
| 3 | `Invalid S3 path provided null` — again both directions | the wizard's projects bucket and encryption key, absent from the API-enabled configuration → `v0.3.2` (`awsds-<env>-smus-projects` + `S3Location`/`KmsKeyArn`; second Put, this time predicted before it ran) |
| 3′ | `Failed to remove EMR EKS IAM roles (System Namespace, Query Engine)` (environments `bowy6k5b0v14i8`, `cthkk9g9ibbxqo`) **and** `Could not resolve KMS key arn:aws:kms:us-west-2:<member-account>:key/a81b1ef3-… to its canonical ARN` | **two independent defects, neither a wizard field**: both service-role trusts pinned the member account where the documented guard is `aws:SourceAccount = the domain account`, and the project CMK's delegate-to-IAM policy reached no service principal → `v0.3.3` (trusts re-aimed; the documented SMUS key-policy statement set, minus the category-2 Redshift/Airflow rows). CloudTrail on both sides held **no datazone event at all** — a cross-account service denial is invisible in the target trail, so the attribution came from the documentation |
| 4 | `Stack creation failed with Parameter 'lifecycleManagement' must be one of AllowedValues` (stack `DataZone-Env-djh2z3p7erhcpc`, CloudFormation 400) | the profile locked `"true"` against the template's `ENABLED`/`DISABLED` enum — and the fix apply then met `Missing required Blueprint parameter(s): bucketName`: **`UpdateProjectProfile` validates what `CreateProjectProfile` never did.** Governance apply, `2 changed`: `ENABLED`, plus the only two required-no-default parameters in all 11 blueprints (`S3Bucket.bucketName`, `S3TableCatalog.catalogName`) as editable placeholders |
| 5 | — | **"O projeto foi criado com sucesso!"** |

Attempt 4 was itself the proof the first five findings landed: the failure had moved inside the member
account — the stage's first CloudFormation-level error — and the three stuck projects all deleted cleanly
in the same sitting ("Os projetos anteriores foram excluídos com sucesso!"), the teardown half of the
trust fix measured. The fourth project deleted cleanly too.

### What success left standing, read in this sitting

`fifth-experimentation` is `ACTIVE` (created 20:58 UTC by the data-scientist SSO identity), its Tooling
environment `ACTIVE`, and stack `DataZone-Env-cdvdkco1klne6o` in Sandbox 1 reads `CREATE_COMPLETE` —
created 20:58:27, roles at 20:58:47, the environment updated 21:02: about four and a half minutes from
click to a working environment, forty resources in the template.

Verification (v) took its first real reading, and the mechanism works via the template. The one
blueprint-provisioned role, `datazone_usr_role_5ihyqdcj9fpl00_cdvdkco1klne6o`, carries
`awsds-sandbox-project-boundary`, and the stack's template shows how: the configuration's write-only
`environmentRolePermissionBoundary` is injected as the `PermissionsBoundary` property of the
`ToolingUserRole` resource (and of the two conditional Bedrock roles). The role's tags close two loops
from this sitting's own fixes: `DomainBucketName = awsds-sandbox-smus-projects`, `KmsKeyId` = the project
CMK. One qualification: the template's two conditional EMR roles (`createEmrResourceInTooling`, false
today) declare no boundary — if EMR-in-Tooling is ever enabled, those two are born unbounded, and that is
AWS's template, not our configuration.

`US-8` first reported the opposite, and the fail was the instrument's (Lesson 30). The check read
boundaries through `iam list-roles`, whose response omits `PermissionsBoundary` by documented contract
(`GetRole`-only, along with `Tags` and `RoleLastUsed`), so it would have said "no boundary" about every
bounded role in existence. It was never caught because until 20:58 today there was no datazone role
anywhere for it to misread: the check's first exercise with a real object falsified it. Fixed in the same
sitting — one `get-role` per discovered role — and the re-run reads
`pass US-8 … all 1 datazone role(s) bounded`, battery otherwise unchanged (0 FAILED; `US-10` notes the
running Tooling apps as the burn they are).

### Files, and what is owed

Touched this closing sitting: `aws/studio.py` (the US-8 fix), `docs/plan/stages/stage-06a-unified-studio.md`
(the owed table's retry row), `CLAUDE.md`, this log and its index cell, and PR #32's body. The seven
rounds' own files — `sagemaker-prereqs` v0.3.0→v0.3.3, both member slices, the governance slice, and
their records — are the branch's earlier commits.

Owed after this sitting: the off-VPN portal reading (user's browser, the input to `README.md`'s item-3
choice), then passes 3-5 and 5.1 — pass 3 now standing on a measured, working create path.

---

## 2026-08-22 — The off-VPN reading: all three rungs pass on both networks, and the item-3 decision is ripe

*Claude's hand, in the sitting the user reported the reading; the reading itself is the user's, from
their browser on both networks, and their report is quoted verbatim (Portuguese — the user's chat
language). Nothing in this entry needs redaction.*

The reading step 1.7 left owed — *create a throwaway project with the tunnel down and record how far
it gets* — ran in one browser sitting, on both sides of the tunnel. The user's report, whole:

> Fora da VPN ou dentro da VPN o resultado é o mesmo: (a), (b) e (c) funcionam normalmente.

Off VPN or on it, the result is the same: **(a) the project provisions, (b) the space starts, (c)
JupyterLab is reachable and usable.** There is no error message to quote, and that absence is the
finding.

### What the reading decides

INT-16's fallback (ii) leaned on two facts: the data access is LF-gated, and *the project compute the
portal fronts is VPC-only*. The second fact is true and does not help. `VpcOnly` governs the **app's**
traffic — its ENIs and its egress live in the VPC — while the **user's** ingress arrives through the
Studio front-end under the portal session, a path neither a permission-set deny nor a VPC boundary
touches. That was an architecture sentence until today; rung (c) working with the tunnel down makes it a
measurement.

So "all user access through the VPN" holds for `README.md`'s items 1 and 2 — the private network and the
AWS control plane — and not for the portal's interactive surface, JupyterLab included, which is the data
scientist's primary one. The missing measurement that kept the item-3 decision open is now taken, and the
decision is ripe. It is the user's, not this entry's: adopt INT-16 fallback (i) — the documented
`DenyUserAccessFromUnauthorizedVPCs` shape on the domain execution role, re-keyed from `aws:SourceVpc` to
the WireGuard EIP, keeping the `aws:userid = *:user-*` third condition that spares the catalog service —
or record acceptance in the threat model (fallback (iii)'s discipline). The recommendation on record is
(i), because `objectives.md`'s sentence names *user access* and this surface is the one a data scientist
works in.

One reading could not be taken in this sitting: the SSO token had expired when Claude went to read the
running apps, so the probe's teardown is recorded as owed-to-confirm rather than as read — whatever the
reading provisioned meters by the hour until its space stops and the project is deleted.

### Files

`README.md` item 3 (the full reach, with the ingress/egress distinction), `docs/plan/integrations.md`
INT-16 (the reading; fallback (ii)'s premise half-measured false; the choice marked ripe), the stage
file's owed row, `CLAUDE.md`, this log and its index cell.

Owed after this sitting: the fallback-(i)-or-acceptance decision (user), the probe's teardown confirmed,
then passes 3-5 + 5.1.

## 2026-08-22 — Whether fallback (i) can work: the premise measured, the cost measured, and why the VPN exists

*Claude's hand. Both readings are Claude's, read-only, on the user's request while the implementation
strategy was being agreed; the paragraph on device trust is the **user's**, given in chat and recorded
here because it entered the project on this date and no file held it. Substitution, declared once: the
two carrier addresses appear as `<carrier address, 21 Aug>` and `<carrier address, 22 Aug>` — they
locate a person, and the finding is that **they differ from each other and from the Elastic IP**, never
the literals.*

The entry above recommends adopting **INT-16 fallback (i)** — the `DenyUserAccessFromUnauthorizedVPCs`
shape on the domain execution role, "re-keyed from `aws:SourceVpc` to the WireGuard EIP". Nothing in the
repository said whether that re-keying can work. A deny on `aws:SourceIp` discriminates only if the
portal user's address reaches that role's request context, and no file recorded a measurement of it. That
is a control recommended on an unrecorded premise, so the premise was measured before a line of Terraform
was written.

### Reading 1 — whether the user's address travels: CloudTrail, Data Governance, `awsds-infra-data`

`lookup-events` over `EventSource = datazone.amazonaws.com`, from 2026-08-21. 770 events under
`awsds-data-studio-domain-execution`, carrying three distinct source addresses:

| `sourceIPAddress` | Events |
|---|---|
| `52.89.212.1` — the WireGuard Elastic IP | 390 |
| `<carrier address, 22 Aug>` | 246 |
| `<carrier address, 21 Aug>` | 134 |

The distribution in time is what makes it conclusive (UTC):

| Hour | Off VPN | On VPN |
|---|---|---|
| 22 Aug 02h | 134 | 143 |
| 22 Aug 05h | 89 | 78 |
| 22 Aug 06h | 157 | 169 |

02h is the 1.7 sitting, 05h/06h the console-contrast sitting — each with its tunnel-up and tunnel-down
halves in the same hour, as the user described them, reconstructed from the trail without reference to
their report. The end user's browser address reaches the execution role's request context, and it changes
when the tunnel state changes. **Fallback (i) is mechanically viable.**

Two by-products. Every session name is `user-<uuid>`, the shape AWS's third condition
(`StringLike aws:userid = *:user-*`) selects, predicted by the 2026-08-19 re-read of the isolation page
and now matched against real sessions. And no call under that role was service-initiated (`invokedBy`
absent on all 770). *(The 691 events with no principal ARN that appeared in the first cut are
`AWSAccount` — the blueprint-configuration applies from the two members. Not portal traffic.)*

One link is an identification rather than a measurement: CloudTrail's `sourceIPAddress` and the IAM key
`aws:SourceIp` are populated from the same request context, so one discriminates if the other does.
Sound, but the policy is only measured after it is applied.

What the window does not show is where a careless reading would go wrong. No non-`user-` session
appeared, which is not evidence that the role only ever carries humans. The window is two days of a
domain that had no project for almost all of it; the catalog had nothing to do. The `*:user-*` carve-out
goes in because AWS wrote it and it costs nothing, not because its necessity was demonstrated here
(Lesson 31: a check inherits the scope of the period it was taken in).

### The trap in taking that reading

The first correlation was wrong and looked right. `cloudwatch get-metric-statistics` rendered its
timestamps in local time (`-03:00`) while CloudTrail returned UTC; lining the two up by the hour field
put a 14 GB spike inside a portal sitting and made the portal look expensive. The tell was structural
rather than semantic — a list requested from midnight came back starting at 21:00 — and the fix was to
stop reading the hour field and print the offset (Lesson 30: the tool's rendering is not a property of
the world). Anything correlating CloudTrail with a CloudWatch metric in this repository has to normalise
the zone first.

### Reading 2 — what the tunnel costs

`NetworkOut` on `awsds-sandbox-vpn`, hourly, both days (local time, as the API returns it):

| Window | Out |
|---|---|
| 1.7 sitting, tunnel-up half (21 Aug 23h) | **9.8 MB** |
| Console-contrast sitting, tunnel-up half (22 Aug 03h) | **18.6 MB** |
| Idle, nobody connected | 0.4 MB/h |
| 21 Aug 14h–16h and 22 Aug 01h–02h | **4.6 + 5.2 + 1.1 + 5.0 + 9.7 GB** |

The gigabytes are the devbox — step 5.0's image build and push, which leave through this host because
`egress/` is `[E]` and down. A portal sitting is tens of megabytes: 18.6 MB at 0.09 USD/GB is
**USD 0.0017**.

Two things that number is not. `NetworkOut` counts every byte leaving the instance and not every byte is
priced the same — the laptop's traffic is internet egress and is charged, the push went to ECR in-region
and by AWS's rules is not; the authoritative figure is the bill, not this metric (Lesson 6). And these
sittings had no project and no JupyterLab, so this bounds the portal shell rather than a working day. It
should be re-read once pass 3's project has been used in anger.

It settles the shape of the argument. The expense is not SageMaker crossing the tunnel; it is the full
tunnel carrying everything else, a 14 GB docker push included. A control was about to be traded away
against a cost that, measured, sits somewhere else (Lesson 7).

### Why the VPN exists — the user's context, recorded because no file held it

> In the real environment the VPN is a **DLP** control: only institution-owned computers can connect,
> and those computers cannot share files out (no removable media, Office 365 DLP). So what a data
> scientist extracts through SageMaker cannot be forwarded freely. On a personal computer, without
> those endpoint controls, it could be.

The VPN is a stand-in for device trust rather than the control itself. The control lives on the endpoint;
an IP allow-list is the cheap way to *observe* that the device is a managed one. Left unwritten, a reader
learns *"IP allow-list = DLP"*, which is the laboratory's compromise rather than the pattern —
`institutional-delta.md` gains a row, and it is also the sentence Stage 11 needs, where DLP is a
requirement in its own right.

It sharpens what the off-VPN reading found. Rung (c) — JupyterLab reachable with the tunnel down — is the
path the DLP argument exists to close, available from an unmanaged laptop.

### The implementation strategy, agreed in this sitting

The user's instinct to isolate the statement in its own file is kept, for a second reason beyond
reversibility: its conditions depend on live infrastructure, the same argument that already split
`shared_denies` from `control_plane_vpn` in `policies-shared.tf`.

The toggle-by-commenting is not kept. The disabled state would be the normal one and nothing would record
it — the indexes and `./aws/studio.py` would describe a statement that is not attached (Lesson 5), and
each flip would be a commit turning a security control on and off with a diff that does not say why. The
undo is `git revert` of one commit whose message says what it does, which is easier than commenting and
leaves the repository never claiming a control it is not running. No flag, no dead code;
`profiles_enabled` remains the precedent if a runtime switch is ever wanted.

### Files

This entry and its index cell. Two corrections of wording elsewhere in this file are noted at the entries
they belong to.

Owed: unchanged — the fallback-(i)-or-acceptance decision is the user's, now with both its premise and
its cost measured; the probe's teardown; passes 3-5 and 5.1.

---

## 2026-08-22 — The plan read back against the closed create path: the findings, the new lesson, and the tag check the merge owed

*Claude's hand, at the user's request ("revisit the stage's findings and review the plan for the next
stages"). No AWS write, no apply — one read-only battery run earlier in the sitting and a `git
rev-parse` are the only commands that touched anything outside this repository. No identifiers to
redact.*

### The pendência first: the post-merge tag check

PR #32 merged (rebase — the branch's commits took new hashes on `main`) and the check the runbook
prescribes read **identical tree hashes** for `sagemaker-prereqs-v0.3.3:terraform-modules/sagemaker-prereqs`
and `main:terraform-modules/sagemaker-prereqs`: the module a consumer pins by tag is byte-identical to
what `main` reviews. The four `v0.3.x` tags are orphaned by the rebase — expected, held by their tags,
never to be re-cut.

### The sweep

Eight parallel read-only reviewers, each holding the session's measured facts against one disjoint file
set (the stage file; stages 7-15 + the plan core; decisions + open questions; lessons + `CLAUDE.md`;
`SMUS.md`/`GOVERNANCE.md`/`AWS_STATE.md`; architecture/conventions/integrations/`README.md`; both
Terraform trees + `PRICING.md`; `aws/` + this log). Sixty-five findings, every one verified against the
session history before an edit was made, all accepted. They fall in the two classes a closed stage
produces: **promises already delivered that nobody struck** (the Status row still owing 5.0's push;
verification rows (v), (vii), (xviii), (xx) unannotated; `AWS_STATE.md` still asserting "no blueprint
configuration and no project profile"; the stages INDEX calling Stage 6 "not started" and still carrying
the un-re-cut pki prerequisite; INT-12/INT-15/INT-16 residuals; D21's uncrossed boundary) and **premises
the measurements falsified** (the project CMK "with no consumer today"; the projects bucket as
"service-created, name `amazon-datazone-*`"; the association's "invitation"; `lifecycleManagement true`;
"SEVEN ENTRIES" over six Bedrock names in both roster copies and the PRICING header; the slice count one
`[E]` behind; `versions.tf`'s "one resource and one attribute"; `GENERAL_PLAN`'s unqualified "only public
entry point" and both `architecture.md` VPN-only claims — qualified with the measurement, the
fallback-(i) decision stated as the user's and deferred, everywhere).

Three corrections deserve their own line. `aws/INDEX.md` still described `US-2` and `US-3`'s
pre-2026-08-21 semantics — visibility as the violation, one direction of judgement — which would have
sent a future reader to re-file step 1.3's success as a finding (the false FAIL Lesson 31 removed).
`aws/studio.py`'s header claimed reads it never makes (`GetDomain`, `ListEnvironmentBlueprints`,
`ListSpaces`, `ListAppImageConfigs`) and omitted one it does (`GetEnvironmentBlueprint`); and `US-8` now
emits an explicit `note` for a live account with zero datazone roles — silence there was the same shape
that hid the `list-roles` defect until the first real role arrived. Stage 14's onboarding choreography
was brought to the measured order and the complete field set (a next member following the old text would
have replayed the five-attempt ladder), and open question 21 received a measured input:
`AddPolicyGrant`/`RemovePolicyGrant` are now exercised by the estate's own member-slice Terraform, so a
blanket Interactive-OU deny on them breaks the estate's own applies — and the question's deferred reading
is unblocked, a real provisioned role existing at last.

### The lessons verdict

Four candidates were weighed against all thirty-eight. One earned a number, **Lesson 39**: what a console
wizard fills and the authoring API does not require is still required, the validator is the deploy AND
the teardown (an incomplete object pins its dependents in both directions), and the strict validator
arrives one act late (`CreateProjectProfile`/`UpdateProjectProfile`'s asymmetry folded in as the second
face; Lesson 16 cited as the inverse shape). Two became dated occurrences under standing numbers: the
trust defect's absent-event attribution under Lesson 24 (ambiguous text → silent text → absent event,
documentation as the outside channel) and the `ListRoles` contract omission under Lesson 30 (the drop can
live in the API's own documented contract; a check no object can falsify). The fourth decomposed into
21/32 and was folded into 39's second face rather than numbered.

### Files

Twenty-six: the stage file (13 — the OQ-21 reading's owed-table row and decision 1's `createEmrResourceInTooling` hook were added when the user asked what remained to revisit), `GENERAL_PLAN.md`, `docs/plan/stages/INDEX.md`,
`stage-14`, `stage-11`, `open-questions.md`, `D21`, `lessons.md` (+39, 24/30 occurrences),
`CLAUDE.md` (key 39 + the Stage-6 bullets), `SMUS.md` (7 — the category-2 promotion checklist on the same question), `GOVERNANCE.md`, `AWS_STATE.md`,
`architecture.md` (3), `integrations.md` (4), `README.md` (2), `conventions.md` (2),
`terraform-live/README.md` (5), both member slices' `data.tf`/`main.tf`, the governance `locals.tf`,
the module's `versions.tf`/`variables.tf`/`outputs.tf` (comment-only — they reach consumers on the
next tag, the `ecr-repo` precedent), `PRICING.md` (3, CloudFormation added to §10), `aws/studio.py`,
`aws/INDEX.md`, this log and its index cell.

One process note, the entry-17 precedent repeating: while this sweep ran, the fallback-(i) sitting (the
entry above) landed its own index-cell update from another session; this entry's first index write was
refused by its own anchor check against the changed cell, re-read, and re-applied as the twenty-first on
top of that sitting's twentieth — two hands, one file, nothing lost, because no write happens over a
state the writer has not seen.

Owed after this sitting: unchanged — the INT-16 decision (user; its premise and cost now measured by the
entry above), the probe project's teardown confirmation, passes 3-5 + 5.1.

## 2026-08-22 — The DNS Firewall allow-list: the missing domains, the wildcard rule, and the diff that will never converge

> Superseded in its diagnosis by the 2026-08-23 entry below, and left standing as evidence. The six
> domains were necessary and nowhere near sufficient: what governs a match is the whole CNAME chain,
> not the name. And the wildcard-depth claim below says *"measured rather than assumed"* when its
> source was documentation — true, but not measured, and that wording is what closed the question for
> a day (Lesson 38, 2026-08-23 occurrence).

*Both hands. The eighteen hostnames are the **user's**, brought back from a working session and taken
as given; the coverage reading, the wildcard measurement, the release and the apply are Claude's, on the
user's request ("revise a whitelist em vpc-egress variables acrescentando os domínios desses sites") and
its explicit authorisation of the commits, the push, the PR and the apply. The user reported the Sandbox
up before the apply. No identifiers to redact.*

### What opened it

A JupyterLab session in SMUS had no internet, and the question was which parameter in this repository
imposes that. The chain was read out of the code, not measured — the SSO token had expired at that point
(`Token for awsds does not exist`), so nothing in the account was queried:

- `sagemakerDomainNetworkType = VpcOnly`, `is_editable = false` (the governance slice's `locals.tf`) puts
  the app's ENIs inside the account's VPC instead of the AWS-managed network;
- Tooling's regional parameters hand it the **private** subnets only (`sagemaker-prereqs/blueprints.tf`);
- the private tier's `0.0.0.0/0` lives in the `[E]` `egress/` slice under `egress_mode = "A"`, never in
  `foundation/`, so it does not exist while that slice is down;
- and where the route does exist, `block-everything-else` (`*` → NXDOMAIN, priority 200) is what makes it
  *limited* internet rather than internet.

Which of the last two was biting was never established, and this entry does not pick one. The two earlier
entries of this day record `egress/` as `[E]` and down; the user then reported the Sandbox up, and
`make status` in the same sitting read `egress` UP, 25 resources, the firewall among them. What was
handed over instead was the distinguishing symptom — a hang is a missing route, an immediate *could not
resolve host* is the firewall — and the instrument, `/awsds/sandbox/dns-firewall`, which carries the rule
action beside the name.

### The coverage reading

| Already covered by | The user's names |
|---|---|
| `*.ubuntu.com` | `archive.ubuntu.com`, `security.ubuntu.com` |
| `*.pythonhosted.org` | `files.pythonhosted.org` |
| `*.crates.io` | `index.crates.io`, `static.crates.io` |
| `*.julialang.org` | `install.`, `pkg.`, `julialang-s3.`, `us-west.pkg.` |
| an exact entry | `pypi.org` |

Six registrable domains were genuinely missing, and each is on the list for a reason the names do not
carry: `public.ecr.aws` (**not** under `amazonaws.com` — the `aws` TLD, and the entry every reading of
*"`*.amazonaws.com` covers AWS"* misses), `astral.sh` (uv bootstraps from `releases.astral.sh`, not from
an index), `rustup.rs` and `rust-lang.org` (the same shape for Rust — the installer host and the
toolchain, neither of them the index), `julialang.net` (`storage.julialang.net`), and `duckdb.org`
(extensions fetched at first query, from inside the notebook process and long after any install step).

### Why the wildcard was measured instead of assumed

`us-west.pkg.julialang.org` sits three labels under `*.julialang.org`, and the whole coverage table above
turns on whether that reaches. The domain-list syntax was re-read rather than recalled: the `*` must
replace an **entire leftmost label** (`*prod.example.com` and `prod*.example.com` are both rejected), and
it matches that label **and every subdomain beneath it at any depth** — but never the apex, which is what
makes the file's pair-every-entry convention correct rather than superstitious. Recorded in
`REFERENCES.md` and beside the pairing rule in `dns-firewall.tf`.

The name a wildcard does not save is `storage.julialang.net`. Julia's package server is
`julialang.`**`org`** and its storage server is `julialang.`**`net`**: depth is crossed, a sibling TLD is
not. An ecosystem is not "on the list" because one of its names is — the trap is now written above the
list, with this as its case.

### The release — Recipe B, and the hook the runbook predicts

1. Commit 1, the module alone (`e863b7b`).
2. `vpc-egress-v0.2.1` tagged and pushed with `--tags`, then asked of origin: `git ls-remote` returned
   the one-line success shape at the same hash `git rev-parse` gives locally.
3. Commit 2, both Interactive callers — refused by the `terraform validate` hook: *"The source address
   was changed since this module was installed"*, §7's block. `terraform init` re-run on both slices
   (each then recording `vpc-egress-v0.2.1` in `.terraform/modules/modules.json`), the commit re-run, all
   hooks passed (`89676eb`).
4. PR #33, unmerged at the close of the sitting.

`production/egress/` is untouched on `v0.1.0`: it never sets `dns_firewall`, whose default is `false`, so
the list is not consulted there at all.

### The apply, and the hazard that made the plans worth reading

`make up ENV=sandbox` applies three `[E]` slices, not one, and `buildbox` takes its AMI from an SSM
public parameter — a newer AL2023 image would have replaced the running build host, whose volume dies
with it. All three were planned first: `egress` `0 to add, 2 to change, 0 to destroy`, `buildbox` and
`probes` both `No changes`. The hazard did not materialise; the reading is what says so.

Then `make up ENV=sandbox AUTO=1`, and the result read back from the API rather than from the apply's own
output: `list-firewall-domains` on `rslvr-fdl-7a0eaf765a5b4333` returns **38 names** — nineteen pairs,
the six new ones present in both forms. Burn unchanged at USD 0.3500/h.

### The findings the apply exposed

The plan on this slice will never be clean, and that costs a check this project relies on. Re-planning
immediately after the successful apply reads `0 to add, 2 to change, 0 to destroy` again. The Route 53
Resolver API canonicalises every entry with a trailing dot — it returns `pypi.org.`, `*.amazonaws.com.`,
and the catch-all list reads `["*."]` — while the code writes them without one, so the provider compares
two spellings of the same list and issues an `UpdateFirewallDomains` on every apply. Pre-existing rather
than introduced here. The cost is specific: *"re-plan reads `No changes`"* is the closing check for every
change in this repository, and it is unavailable on both Interactive `egress/` slices — a future reader
sees all 38 names churn and cannot tell an edit from the noise. The fix is a hypothesis and not a reading
(write the defaults in the dotted FQDN form) and needs one apply cycle, because it could normalise the
other way and produce the mirror diff.

This list binds the whole VPC, `buildbox` included. The rule group associates to the **VPC id** rather
than to a route table, so the isolated tier's build host is filtered by it too — even though its egress
leaves through the WireGuard NAT instance and never touches this slice's NAT. Its security-group comment
names what it pulls (`public.ecr.aws`, PyPI, conda-forge, julialang, `static.rust-lang.org`) and defers
the naming to here; two of those five were not on the list. Never exercised — no build has run while
`egress/` was up. Written into `variables.tf` beside the list, because nothing else names the coupling.

One state observation, and not a finding of this work: `make status` reads `buildbox` **and** `probes`
both UP. `layers.py` records the two as a **conflict** rather than a dependency — the perimeter probe
measures the isolated tier's *absence* of a default route and the buildbox's whole mechanism is adding
one — and the exclusion is enforced by `./scripts/buildbox.py`, which `make up` does not call. Both were
already up before this sitting's apply.

### Files

Six plus this log: `terraform-modules/vpc-egress/variables.tf` (the six pairs, the reasons block re-cut
around them, and the two notes above), `dns-firewall.tf` (the wildcard semantics beside the pairing rule
they explain), `docs/REFERENCES.md` (the domain-list syntax reading),
`terraform-live/{sandbox,development}/egress/main.tf` (the ref bump), this log and its index cell. One
tag, `vpc-egress-v0.2.1`.

Owed after this sitting: unchanged — the INT-16 decision, the probe project's teardown confirmation,
passes 3-5 + 5.1. Plus one new and small: `development/egress/` carries the bump in code and not in the
account. It is down, and picks `v0.2.1` up on its next `make up`.

## 2026-08-23 — Step 4.3 ran: the allow-list was never a list of names, and a correct hypothesis was abandoned on a log that named the wrong object

*Both hands, and the split matters for this one. The two terminal transcripts — `uv pip install pandas`
and `apt install htop` from a JupyterLab terminal in a real project — are the **user's**, pasted and
taken verbatim; so is the SSO session that made the rest possible, the authorisation to drive the
buildbox over SSM, and the apply. The resolver readings, the query-log analysis, the probes and the
redesign are Claude's. No identifiers to redact.*

### What the session showed

`uv pip install pandas` resolved the index, found `pandas==3.0.5`, and died fetching the wheel from
`files.pythonhosted.org` (*"dns error … Name or service not known"*), while `wget pythonhosted.org` in
the same shell succeeded. `apt install htop` died the same way on `archive.ubuntu.com`. `getent hosts
public.ecr.aws` and `curl https://static.rust-lang.org/` returned nothing — and `public.ecr.aws` had been
added to the allow-list the previous day, as an exact entry.

### The wrong turn

The first reading was the right one: resolving each failing name showed a **CNAME leaving the
allow-listed domain** — `files.pythonhosted.org` → Fastly, `public.ecr.aws` → Global Accelerator,
`archive.ubuntu.com` → Cloudflare — while every name that worked answered with A records directly.

Then the Resolver query log was read for attribution, and it appeared to refute that. For every failing
name the log reported `BLOCK` against the queried name with the catch-all domain list id, which reads as
*"this name is not on the allow-list"*. `checkip.amazonaws.com` appeared blocked although
`*.amazonaws.com` has been listed since the beginning; `public.ecr.aws` appeared blocked 75 minutes after
its own list finished updating (`DomainCount 38`, `Status COMPLETE`). And in 881 records there was not
one `ALLOW` — the names that worked carried no `firewall_rule_action` at all. On that reading the
conclusion was that the ALLOW rule matched nothing, and the hypothesis was dropped.

The log was naming the wrong object. The block was caused by a CNAME target one hop down, a name the log
never prints; and an ALLOW match populates no `firewall_rule_action` in log version `1.100000`, so
allowed names looked un-evaluated. Two ambiguities in one field, both pointing the same wrong way.
Recorded as a dated occurrence under **Lesson 24**: the discriminator cannot be a better reading of the
answer.

### What settled it: a paired probe, from a second host, under one rule shape

Run from the buildbox over SSM (`AWS-RunShellScript`, the fenced write API, user-authorised), against
entries chosen so that only one variable differed:

| Entry on the list | Name queried | Chain | Result |
|---|---|---|---|
| `*.duckdb.org` | `blobs.duckdb.org` | A records | **RESOLVED** |
| `*.astral.sh` | `releases.astral.sh` | A records | **RESOLVED** |
| `*.crates.io` | `index.crates.io` | → Fastly | **FAILED** |
| `*.r-project.org` | `cloud.r-project.org` | → CloudFront | **FAILED** |

Same rule, same wildcard depth, opposite outcomes, one variable. **DNS Firewall evaluates the whole
resolution chain.** The one apparent counterexample was checked rather than waved through:
`julialang.net` failed because its apex has no A record at all — ordinary DNS, not the firewall.

### What that means for design A

Every ecosystem serves its artifacts from a shared CDN. Of the twenty-one hostnames the four required
ecosystems use, fourteen are CNAMEs leaving any plausible allow-list. So the list carried every index and
no download path — `pip`, `cargo`, `rustup`, CRAN, `apt` and ECR Public all broken — and the only fix is
to allow `*.fastly.net`, `*.cloudfront.net`, `*.cdn.cloudflare.net`, `*.fastlydns.net` and
`*.awsglobalaccelerator.com`, which are self-service: anyone can publish into them in minutes. Allowing
them ends the control. This is step 6.1's input, not this step's problem to solve.

### The estate blocking itself

`datazone.<region>.api.aws` — 52 blocked lookups in one session. SMUS's own control plane, on the `aws`
TLD that no `*.amazonaws.com` wildcard reaches, and uncovered by the `datazone` interface endpoint, whose
private DNS is the `amazonaws.com` spelling. Two more of the same shape, left alone: `time.aws.com` (54)
and `cdn.amazonlinux.com` (2).

### The redesign, on the user's instruction

`vpc-egress-v0.3.0`: the module default becomes **empty**, and the ALLOW **rule** is gated on the list
having content — a caller declaring nothing now gets no allow rule, the catch-all alone, and NXDOMAIN on
every lookup. Each Interactive slice declares its own set, which the two accounts already needed:
Sandbox carries `sandbox.internal`, Development authors no zone and carries only Production's two. The
cost side is written into the module: two lists can now diverge and nothing compares them.

Applied to Sandbox 2026-08-23 — `0 added, 2 changed, 0 destroyed`, `buildbox` and `probes` planned
`No changes` first because `make up` applies all three and the build host takes its AMI from an SSM
parameter. 18 names, read back `COMPLETE` from the API. `development/egress/` has the bump in code only;
its slice is down.

### The verification, behavioural rather than read-back

From inside the VPC, 23 of 23 as designed, nothing unexpected. Resolving: `datazone.<region>.api.aws`,
both conda hosts, `us-west.pkg.julialang.org`, `storage.julialang.net`, `releases.astral.sh`, both DuckDB
hosts, `pypi.org`, `sts.<region>.amazonaws.com`. Blocked: the eight CDN-backed artifact hosts, the
`google.com` control, and the five entries removed for serving no path (`crates.io`, `ubuntu.com`,
`debian.org`, `r-project.org`, `duckdb.org`).

`us-west.pkg.julialang.org` resolving is the strongest single result. It is a CNAME to
`us-west.pkg.julialang.net`, and it works because both are on the list — the chain closing inside the
allow-list, the mechanism confirmed in the positive direction rather than only through failures. Julia
therefore has a working path, provided `JULIA_PKG_SERVER` points at the regional server; the default
`pkg.julialang.org` is Fastly.

### Files

Ten plus this log. Code: `terraform-modules/vpc-egress/variables.tf` and `dns-firewall.tf` (v0.3.0 — the
empty default, the gated rule, the chain rule written where a name gets added), both Interactive
`egress/main.tf` (the lists, and `datazone.${var.region}.api.aws` — step 9.1's gate caught the region
literal, and the interpolation is better code). Docs: `stage-06` (4.1 rewritten, 4.3 recorded as run, the
Status row), `architecture.md` §4.3 (design A's weakness restated — *against accident it does not work
either*), `REFERENCES.md`, `lessons.md` (occurrences under **24** and **38**), `CLAUDE.md`,
`sandbox/buildbox/main.tf` and `runbooks/buildbox.md` (**build with `egress/` down** — while it is up
this host cannot pull `public.ecr.aws`, and adding the name does not fix it).

The previous entry's account of this is superseded, and the pointer is on it rather than an edit: it
recorded six missing domains as the explanation and the wildcard-depth reading as the finding. The
domains were necessary and nowhere near sufficient, and the depth reading came from documentation while
being written down as *"measured"* — Lesson 38's occurrence.

Owed after this sitting: passes 3 and 5 plus 5.1; 4.2's measurement half; 4.3's friction reading — what a
working day costs under the names that do work, the other half of step 6.1's evidence. And the INT-16
decision, unchanged.

## 2026-08-23 — Most of the names are CDN-fronted: "does it use a CDN" was the wrong question, and the sentence that hid it was true

*Second sitting of the day, and a quiet one: **no AWS call, no SSO session, nothing applied**. The
question that opened it is the **user's**, as is every authorisation to commit and push and the decision
to leave the number-40 lesson uncut. The measurements, the corrections and the script are Claude's. No
identifiers to redact.*

### What opened it — a verification question, not a failure

The user asked how one verifies that a name goes through a CDN, naming `static.rust-lang.org`. Nothing
was broken. The allow-list applied that morning was working, `US-8` was green, and the previous entry had
just closed step 4.3.

The answer is one command, and the form matters:

```
dig +noall +answer static.rust-lang.org
  static.rust-lang.org.        CNAME  fastly-static.rust-lang.org.
  fastly-static.rust-lang.org. CNAME  dualstack.k.sni.global.fastly.net.
  dualstack.k.sni.global.fastly.net.  A  151.101.178.137
```

`+short` was what the freshly written module comment prescribed, and it is the wrong form: it flattens the
answer into a column of bare values and hides the **record type**, which is the discriminator. Three names
in that chain, two of them unlistable.

### The measurement

Rather than answer from the four names already in hand, every name on both lists was resolved and every
answer address attributed by `whois` and by response header. That produced the finding:

| Name | Owner of the answer address | Shape |
|---|---|---|
| `datazone.<region>.api.aws` | **CloudFront** (`via: … cloudfront.net`, `x-amz-cf-pop`) | flat |
| `pypi.org` | **Fastly** (`x-served-by: cache-…`) | flat |
| `conda.anaconda.org`, `repo.anaconda.com` | **Cloudflare** | flat |
| `storage.julialang.net` | **Cloudflare** | flat |
| `releases.astral.sh` | **Cloudflare** | flat |
| `extensions.duckdb.org`, `blobs.duckdb.org` | **Cloudflare** | flat |
| `us-west.pkg.julialang.org` → `.net` | Amazon | CNAME, own namespace |

Eight of the nine external names are CDN-fronted. Exactly one — `us-west.pkg.julialang.net` — is a host
of its own. They resolve because the authoritative side **flattens**: the A record is served under the
name that was queried, so the chain never leaves the list and the firewall matches.

The object the firewall matches is the shape of the DNS answer, never the provider. Whether a CDN serves
the bytes afterwards is not its business.

### The sentence was true

The previous entry said *"every name that worked answered with A records directly"*. That is correct, was
correct when written, and remains correct. The module comment derived a rule from it — *"a name that
answers with A records only is listable"* — and that rule is also correct: every name it admits does
work.

What was wrong was neither the sentence nor the rule but the model a reader builds from them, that A
records mean *not a CDN*. Under that model the estate's own allow-list is a list of non-CDN hosts, and it
never was. The user's design instruction of the previous day — *"only the cases that do not go through a
CDN"* — describes almost nothing, and the list that came out of it was right for a reason nobody had
stated.

Nothing would have caught this. Every gate in this repository reads text or structure; none reads a
model, and both the sentence and the rule pass any test one could write for them. It surfaced only
because someone asked how to verify a claim that was already believed.

*Candidate for lesson 40, left uncut and recorded here rather than in `lessons.md`, because cutting a
number is authorship and the key belongs in a `CLAUDE.md` that is over its budget:* **a true statement
can carry a false model, and the model is what gets reused.** It sits beside Lesson 38's occurrence from
the morning — a documentation reading written down as *"measured"* — as the second way this arc produced
a defect no reviewer would flag: the first was a false claim in true clothing, the second a true claim in
false clothing.

### What was corrected

The rule became three shapes rather than two, and the missing one is the shape the estate uses: a CNAME
staying inside the project's own namespace is listable if every hop is listed, which is why
`us-west.pkg.julialang.net` sits beside the `.org` and is load-bearing rather than decoration. The third
shape — a CNAME into a shared multi-tenant namespace — remains the unusable one, and the note that
listing its tail *ends* the control stayed where it was.

`architecture.md` §4.3, `stage-06` 4.1 and the buildbox files were left as the morning had them: their
statements are about **what has no path**, which this measurement does not touch.

### `EXC-05` — the risk, registered by its symptom

Flattening is a switch its owner controls. The day one of the eight turns it off, that name answers with
a CNAME, its chain leaves the list, and the lookup is blocked — and the query log will report the block
against the queried name, the misattribution that cost a correct hypothesis nine hours earlier in this
same file.

It is filed under the **symptom** rather than the cause: *a name still on the list, code untouched, stops
resolving inside the VPC*. That is the sentence someone will be holding. The disposition names the one
command, and says the repair is not to list the CNAME target.

### The instrument, and the control that makes it one

`aws/dns-allowlist.py`. It re-resolves every name on both lists and reports the chain the firewall would
evaluate, the verdict (`ok-flat` / `ok-chain` / **`BROKEN`**), the terminal address, and with `--whois`
who owns it.

`DN-1` every queryable name answers · `DN-2` every chain stays inside its own list — the `EXC-05` alarm ·
`DN-3` the two Interactive lists carry the same external names · `DN-4` the exposure count, a note.
Exits 2 on a failure. First run: **22 names, DN-1/2/3 pass, 20 resolve flat.**

`DN-3` is the one nothing else did. `vpc-egress` v0.3.0 moved the list to the callers and its own comment
admits the cost — two slices that can diverge, with nothing mechanical comparing them. That sentence was
written the previous day as an accepted cost; it is now closed for the price of six lines.

The negative control, run because a check that passes either way is not a check (Lesson 13): `DN-2`
against `static.rust-lang.org` with only that name listed returned `BROKEN` and named both uncovered
hops; the same answer with every hop listed returned `ok-chain`. The wildcard semantics were tested in
the same pass: `*.foo.com` covers `a.b.foo.com`, does not cover `foo.com`, and does not match
`barfoo.com` by substring.

Two deviations from `aws/INDEX.md`'s norms, both deliberate. It needs no AWS identity — every other
script there photographs AWS and this one photographs the public DNS the allow-list depends on, which is
not AWS's to answer. And `--from-api` is not the default, because `egress/` is `[E]` and down most of the
time: a check that only ran while the slice was up would not be running at the moment it matters, which
is *before* it goes up.

One extraction bug was caught in its own trap. `whois 151.101.64.223` answers first with RIPE's
`NON-RIPE-NCC-MANAGED-ADDRESS-BLOCK` placeholder and only then refers to ARIN, which says `Fastly, Inc.`.
Taking the first owner-shaped line printed the placeholder under a column headed OWNER — an appearance of
a reading, in a script written to stop that. Placeholders are dropped and `OrgName` preferred.

### What this sitting did not establish

The resolver is not the VPC's. Every reading here came from a laptop, and a CDN can steer a chain by
geography or by EDNS client subnet, so a name can be flat here and a CNAME there. The script says so in
its header, in its report and in its index row. A `BROKEN` row is real from any vantage point; an `ok` row
is no reason to worry from this one. The proof stays what it was: a resolution from inside the VPC.

### Files

Six plus this log, across two commits. Code: `terraform-modules/vpc-egress/variables.tf` (three shapes,
the eight names, the flattening dependency), both Interactive `egress/main.tf` (the same paragraph where
the list is), **`aws/dns-allowlist.py`** (new). Docs: `docs/AWS_STATE.md` (**`EXC-05`**), `aws/INDEX.md`
(the row, and a preamble paragraph on why one script here has no identity columns).

*Two files, `Makefile` and `scripts/slices.py`, were modified in the working tree by another hand while
this sitting was running — a `slices.py envs` feature feeding `make help` and the missing-`ENV` guard.
They were unstaged before committing here and left untouched; that hand committed them itself, onto this
same branch, as `97d26dd`. Recorded because a working tree with two authors in it is the condition under
which someone else's change gets swept into an unrelated commit.*

Owed after this sitting: unchanged from the morning — passes 3 and 5 plus 5.1, 4.2's measurement half,
4.3's friction reading, and the INT-16 decision. Available and not taken, because it is the user's call:
a `make check-dns` target in the `check-ou` family, since the script needs the network and `make check`
is offline by contract.

## 2026-08-23 — The laptop reaches the project's S3 path, and the persona set hit its ceiling doing it

*Third sitting of the day. **The requirement is the user's**, as are the three candidate strategies it
arrived with, the choice of 1-A over them, the choice of option A when the first shape did not fit, every
authorisation to commit, push and open the PR, and **all three applies, run by the user's own hand**. The
investigation, the library, the Terraform, the adversarial review and the documentation are Claude's. No
AWS write was made by Claude in this sitting. No identifiers to redact.*

### What opened it, and the answer measured dead

The user asked for a `boto3`-based library letting a data scientist on their laptop, outside Studio, read,
write and list the S3 storage their SMUS project shows — and proposed three ways it might be done: (1) it
may already work, (2) statements on the projects bucket, (3) a separate bucket mapped into the project.
The user also named the doubt that turned out to be the whole thing: *"acredito que ao ler/escrever os
arquivos via interface do SageMaker o aplicativo utilize uma role do SageMaker de forma independente do
usuário sso"*.

That doubt is correct and it is the design. With TIP `false` (decision 2, non-editable), Studio acts as
the **project role**; the persona's own set was read and holds no allow on `awsds-sandbox-smus-projects`
and none on the project CMK. So (1) as stated is dead, and the reason kills (2) and (3) together: neither
a bucket policy nor a key policy can see *project membership* or an *SSO group* — both would have to
enumerate project ids that exist in no Terraform state, producing a second permission surface over objects
the SMUS machinery already governs.

### What the investigation found parked in the account

Four readings, all read-only, and the third is the one the strategy is built on:

- the project role reaches `…/<domain>/<project>/*` by **principal-tag substitution** in AWS's managed
  policies (`${aws:PrincipalTag/DomainBucketName}` and friends) — the `*/dzd*/<project>/` path claim in
  `sagemaker-prereqs/s3.tf` confirmed as a mechanism rather than a literal;
- its trust admits **no human principal** — DataZone, thirteen service principals and the provisioning
  role — so `sts:AssumeRole` from a laptop is impossible whatever the identity policy says;
- **SMUS had already provisioned an S3 Access Grants instance** (`default`, created at first project
  provisioning) with one location per project, `LocationScope` = the project prefix and the location's
  IAM role = the project role, `enableS3AccessGrantsForTools = true` on the environment — and zero grants.
  The vending machinery for this requirement was in the account, unused;
- `GetEnvironmentCredentials`, the obvious DataZone path, is deprecated inside AWS's own SDK:
  `sagemaker-studio` 1.1.31 marks its wrapper *"uses GetEnvironmentCredentials which is being removed"* and
  delegates to `GetConnection(withSecret=True)`.

The user chose **1-A**: vend through S3 Access Grants, so the laptop borrows the project role scoped to
the granted prefix — the same identity Studio uses, and no second surface over the bucket or the CMK.

### The library

`s3-read-write/`, an independent `uv` project with `boto3` as the only runtime dependency, conventions
taken from the user's `benes3` (session-first functions, a pagination helper, `py.typed`). Two modules on
one seam: `vending.py` holds every SMUS-specific fact and returns a scoped `boto3.Session`; `s3.py` is
ordinary read/write/list that knows nothing about SMUS. AWS's own `sagemaker-studio` SDK was not used — no
public repository, ~10 database drivers, and it sets `AWS_DATA_PATH` process-wide at import.

### The wall, and the instrument that had been reporting it

The statement was written inline in `DataScientistAccess`, and the slice's own precondition refused it:
`terraform output inline_policy_bytes` reads **10217** against `var.inline_policy_max_bytes` of **10240** —
23 characters of headroom against the ~251 the statement costs.

That ceiling is not a house preference: a permission set becomes an IAM role in every account it is
provisioned into, where the inline limit is 10240, so raising the threshold only moves the failure to
provisioning time, per account, silently. `identity/sso/README.md` had prescribed the answer before anyone
needed it — *"the answer is a customer-managed policy, not a larger threshold"* — and the output exists,
in its own words, to let somebody *"see the margin shrinking before it does"*. It did. The user chose
**option A**, the prescribed one.

### What option A turned out to be worth beyond fitting

Two things that were not the reason for choosing it:

- **the per-account form is better than the inline one was.** One document serving N accounts had to pin a
  single account's Access Grants instance, so the statement was Sandbox-only by construction. Each
  account's policy now names its own instance, read from the caller. Development's does not exist yet and
  the policy is inert there — an IAM policy may name a resource that does not exist;
- **decision 4's stated blocker had expired.** Its reason — *"no governed account has a `foundation/` slice
  yet"* — stopped being true at Stage 3, and this change demonstrated the whole mechanism end to end. The
  README now says so. The boundary stays deferred on its own merits; what is gone is the sentence
  underneath it, which would otherwise have been inherited as a live blocker.

The name is generated, not typed: `PERSONA_VENDING_POLICY_NAME` in `scripts/tfhygiene/backend.py`, emitted
into three slices' tfvars, because a customer-managed policy is referenced **by name** and one reference
must resolve in both member accounts. It carries the `org` token for that same reason — an `<env>` token
would make the two objects' names differ.

### The apply, and the read-back that is the actual proof

Three slices, members before `identity/sso`, applied in that order by the user. Plans read `1 to add` in
each `foundation` (Sandbox also carried one pre-existing in-place change: a stale ingress description from
`e3885a7`'s devbox → buildbox rename, never applied) and `1 to add` in `identity/sso`, where the size
precondition passed with the headroom restored.

The verification did not come from the provisioning-status API, which returned no useful rows. It came
from the roles, where the effect lands: `AWSReservedSSO_DataScientistAccess_*` in both member accounts
lists `awsds-org-project-storage-vending` beside `CloudWatchLogsReadOnlyAccess`. The two policy objects
read back `v1`, each naming its own account's `access-grants/default`, and the two accounts are distinct,
which is the per-account claim above measured rather than asserted. Grants remain zero.

### The price nobody publishes

S3 Access Grants requests cost **USD 0.03 per 1,000** (both Regions; deletes free). The S3 pricing page,
the user guide and the FAQ were all read and none of them mentions a charge — the meter is written only in
the Price List offer file. A reasoned answer would have been *"no separate charge"*, and it would have
been wrong (Lesson 6).

### The review, and what it found

Three lenses (AWS mechanics, repo conventions, security), every finding adversarially verified: 7
confirmed and applied, 3 refuted.

- **the no-delete promise was false.** Access Grants' `READWRITE` includes `s3:DeleteObject` and the
  service has no put-without-delete level, so the library's missing delete helper is an API-surface
  convention rather than a control (Lesson 5). Three files said otherwise; all three now say what is true.
- **grants are membership-blind.** Access Grants never consults SMUS project membership, so once a project
  holds a grant, every `DataScientistAccess` holder vends for it, member or not — strictly coarser than
  Studio's own gate. Accepted with the decision, and now written where a reader meets it.
- **the on-VPN branch is unmeasured.** `DenyControlPlaneOffVpn` denies off-tunnel whichever branch is
  asked — that half is invariant — but which branch admits the vending call on-tunnel is a routing fact
  nobody has read. `aws:SourceVpce` via the gateway is the expectation (the pass-4d split). The paragraph
  in `persona-vending.tf` is hedged on purpose and the first `GetDataAccess` CloudTrail event replaces it.

### What this sitting raised and did not answer — open question 22

Asked by the user while deciding option A: *if we manage our own policy, what happens when AWS revises a
managed one, and can we monitor it?* Answering it exposed that nothing in this repository notices such a
revision, and that the exposure is not where the question assumed. The persona's permissions were already
ours; what is AWS's, and load-bearing, sits on the **project role**:
`SageMakerStudioProjectUserRolePolicy` **v74** and `SageMakerStudioProjectRoleMachineLearningPolicy`
**v42**, both revised 2026-08-11, carrying the S3, KMS and Access Grants statements this strategy vends
through — plus `SageMakerStudioProjectProvisioningRolePolicy` **v81**, which a bucket-naming argument rests
on. Two claims here are written against a version number in prose and nothing re-reads them. AWS emits no
CloudTrail event for its own revisions, so any answer is a stored (version, hash) pair and an instrument
that fails when it moves. Registered rather than built, on the user's instruction.

### Files

Fifteen plus this log, across three commits. New: `s3-read-write/` (the library, its README, the demo),
`terraform-live/{sandbox,development}/foundation/persona-vending.tf`. Changed:
`scripts/tfhygiene/backend.py` (the generated name), `identity/sso/` (`permission-sets.tf`,
`policies-data-scientists.tf`, `locals.tf`, `variables.tf`, `README.md`), both members' `variables.tf`.
Docs: `docs/SMUS.md` (S3 relationship **1a**), `docs/AWS_STATE.md` (the row), `docs/PRICING.md` (§5),
`docs/REFERENCES.md`, `docs/plan/conventions.md` (§6, both member `foundation/` lines),
`docs/plan/open-questions.md` (**22**).

Owed after this sitting: the per-project grant, the only object that opens a path and a write the user
authorizes per occurrence; then the first-run probe as the persona, which settles the last unknown
(SSE-KMS end to end through a vended, scope-reduced session) and yields the CloudTrail reading the hedged
paragraph is waiting for. Stage 6's own ledger is unchanged by this sitting: passes 3 and 5 plus 5.1,
4.2's measurement half, 4.3's friction reading, and the INT-16 decision.

## 2026-08-23 — The VPN pin was correct in the case it was measured in, and the estate's own endpoints were the case it missed

*Fourth sitting of the day, continuous with the third: the vending path was applied and the first run of the
probe failed. **Every AWS call in it is the user's** — the persona login, the three client checks and the two
`dig`s that settled it; Claude held no session for most of it (`aws sso logout` had cleared the infrastructure
token, which is the documented remedy for the token-slot trap and takes every session with it). The reading,
the diagnosis and the fix are Claude's. **The fix is written and NOT applied.** Account ids and the persona's
address appear in the user's pasted errors and are redacted here as `<the Sandbox account>` and
`<the data scientist user>`.*

### The readings that could not both be true

The persona signed in, and `aws sts get-caller-identity --profile awsds-scientist-sandbox` came back:

```
AccessDenied … User: arn:aws:sts::<the Sandbox account>:assumed-role/
  AWSReservedSSO_DataScientistAccess_37932702010107f8/<the data scientist user>
  is not authorized to perform: sts:GetCallerIdentity on resource: Resource
  with an explicit deny in an identity-based policy
```

The wording attributes itself: an SCP says *service control policy*, a boundary says *permissions boundary*,
and of the denies these six documents carry only `DenyControlPlaneOffVpn` reaches `sts:`. So the tunnel was
the suspect — except the tunnel was up, and the check that proves it is the one the pin depends on:

```
curl -s https://checkip.amazonaws.com
52.89.212.1
```

That is the address the deny compares against. A request from it cannot satisfy `NotIpAddress`, so the deny
should not have fired. Both readings were true, and they were reading different paths.

### What the estate does to its own operator while `egress/` is up

Three facts already in the repository, which had never been put in one sentence:

- the client config points DNS at the **VPC resolver** (`10.20.0.2`) — §C's five values, by design;
- `vpc-egress` creates interface endpoints with **`private_dns_enabled = true`**, and `sts` is in
  `core_services` beside `logs`, `kms`, `ecr.*`, `athena`, `glue`, `lakeformation`;
- the deny's third branch listed the home's two **gateway** endpoint ids, deliberately — interface endpoint
  ids are `[E]`, new on every `make up`, and Lesson 3 forbids anchoring on them.

So with `egress/` up, `sts.us-west-2.amazonaws.com` resolves **inside** the VPC, the call takes the interface
endpoint, and it arrives carrying that endpoint's id — which the list did not carry and may never carry. All
three conditions hold at once and the deny fires. `checkip` keeps reading the EIP because nothing fronts it:
that one really does leave by the IGW.

### The measurement, with the negative control that makes it one

```
dig +short sts.us-west-2.amazonaws.com   →  10.20.12.229          (private: the interface endpoint)
dig +short s3.us-west-2.amazonaws.com    →  3.5.81.24, 16.15.…    (public: the gateway does no private DNS)
```

The second line is what turns the first from a plausible story into a reading (Lesson 13): the two services
differ in the way the hypothesis requires, and S3 — the case 4d measured and fixed — still behaves as 4d
described. The earlier fix was not wrong; it was complete for the path it was measured on.

### The fix: a swap, not a fourth condition

`aws:SourceVpce` → **`aws:SourceVpc`**, on the VPN home's VPC id, read from the same `vpn_home` remote state
the Elastic IP already comes from. Three reasons it is a swap:

- **it subsumes** what it replaces — a request through any endpoint in that VPC carries both keys, so the S3
  gateway path that 4d fixed keeps passing untouched;
- **the anchor is `[P]`** — a VPC id survives every `make up`, which is what Lesson 3 prescribes in its own
  words: *"anchor on the `[P]` S3 gateway endpoint, or on `aws:SourceVpc`"*;
- **it is smaller**, and that mattered: the `data_scientist` document had 23 characters of headroom hours
  earlier, and one VPC id costs less than two vpce ids. A fourth condition would have re-hit the ceiling the
  same day the ceiling was first paid for.

What it widens is what the control means: the persona works from inside the perimeter. It admits no in-VPC
workload wearing that identity — a persona role is reachable through the IdC sign-in and by no instance
profile. The plan-time guard beside it swapped with it (`vpce-` → `vpc-` shape), keeping its diagnostic.

### What this says about the control, beyond the bug

The pin has been wrong twice in the same direction and both times the same way: it was written against the
path somebody had just measured, and the estate had another path. 4d found the gateway split; today found
the interface one; the durable form names the *network* rather than the *doors in it*. `curl checkip`
proves the tunnel is full — it does not prove that the call you are about to make will leave the same way,
and while `egress/` is up most AWS API calls will not.

### Files

Four plus this log. `terraform-live/identity/sso/`: `locals.tf` (the local swapped, both halves of the
measurement beside the values), `policies-shared.tf` (the condition and the branch's comment),
`permission-sets.tf` (the guard). Docs: `docs/AWS_STATE.md` (the row, with the superseded form kept as
history), `docs/NETWORK.md` (§the tunnel's path — the split is three-way).

Owed after this sitting: the apply, which re-provisions all six persona sets and is the user's; then the
probe run this sitting interrupted — the per-project grant, `examples/demo.py`, and the CloudTrail reading
the `persona-vending.tf` paragraph is still hedged against. That reading is half-answered in advance: the
vending call will present a vpce id, not the Elastic IP.

## 2026-08-23 — The path runs end to end, and the tunnel question was two questions

*Fifth sitting of the day, closing the third and fourth. **The user applied the pin fix, created the
per-project grant and ran the probe**; Claude read the plan, held the apply's authorisation from the user,
and took the readings. Account ids and the persona's address appear in pasted output and are redacted.*

### What the run proved, in one line each

```
Grants available to this identity: 1
  READWRITE s3://awsds-sandbox-smus-projects/dzd-…/avhvbqn37ty7m8/shared/*
Vended identity: …assumed-role/datazone_usr_role_avhvbqn37ty7m8_…/access-grants-<uuid>
Wrote …/shared/s3-read-write-demo/hello.txt
Objects under …/shared/: 5   (.libs.json, README.md, getting_started.ipynb, the demo object)
Read back OK
```

- **The laptop is the project role.** The vended ARN is `datazone_usr_role_…`, in a session the vend names
  `access-grants-<uuid>` — attributable as a vend rather than as an assume, worth knowing before anyone
  reads a trail.
- **The grant's scope composed correctly** — `…/avhvbqn37ty7m8/shared/*`, the location scope's trailing
  slash plus `S3SubPrefix='shared/*'`, the concatenation AWS documents and does not validate.
- **SSE-KMS passes through a vended, scope-reduced session.** That was the one thing the strategy analysis
  could not settle by reading, and the write settled it: the persona holds nothing on the bucket and
  nothing on the project CMK, and the object landed anyway, because the credentials are the project role's.
- **The listing shows the Studio file browser's own content** — `getting_started.ipynb`, `README.md`,
  `.libs.json`. The requirement was "the S3 storage visible in their project", and that is what came back.

### The tunnel question, decomposed rather than answered

The hedged paragraph asked which branch of `DenyControlPlaneOffVpn` admits the vending call. The run shows
the path needs both, for different reasons:

- **`sts:GetCallerIdentity`** — which the library calls to learn the account id `s3control` demands — takes
  the VPC's `sts` interface endpoint and is admitted by `aws:SourceVpc`. This is measured by the failure:
  before that branch existed, this was the call that was explicitly denied with the tunnel up.
- **`s3control`** has no endpoint in this VPC — the `vpc-egress` core list is `sts, logs, kms, ecr.api,
  ecr.dkr, athena, glue, lakeformation` and Sandbox's extras are `sagemaker.*, datazone` — so
  `ListCallerAccessGrants` and `GetDataAccess` resolve publicly, leave by the IGW and are admitted by
  `aws:SourceIp`.

The second bullet is derived from the endpoint lists rather than read, and the paragraph now says so along
with the event that would confirm it (`GetDataAccess` carrying the Elastic IP and no `vpcEndpointId`). It
is left falsifiable on purpose: an `s3control` endpoint added to `extra_services` later would move that
call to the other branch with nothing announcing it.

### One change to the library

`_account_id` is now memoised per session (a `WeakKeyDictionary`). The reason is not the round trip: STS
and s3control turned out to travel **different paths from the same laptop**, so an STS call the work does
not need is one more independent way to fail. Three STS calls per run became one.

### Files

Five plus this log. `s3-read-write/`: `vending.py` (the memo), `README.md` (the first-run reading, and the
tunnel question decomposed). `terraform-live/{sandbox,development}/foundation/persona-vending.tf` (the
hedged paragraph replaced by the two-branch account). `docs/AWS_STATE.md` (the vending row: one grant, and
the end-to-end proof).

Owed after this sitting: **the CloudTrail confirmation** of the s3control half, which needs an
infrastructure session; and the user's own `f4734dd` — a `"*"` added to the DNS Firewall allow-list while
debugging this, which did not bear on the fault and, if applied, makes design A's allow-list decorative.
Raised twice in the sitting, not acted on: it is the user's to keep or revert.

## 2026-08-24 — The CloudTrail reading, and the derivation it refuted

*Sixth sitting, minutes after the fifth: the user logged the infrastructure user back in and said the tunnel
was down, which made the reading possible (`InfrastructureAccess` is the one set carrying no VPN pin) and
handed the day an unplanned negative control. The reading and the correction are Claude's; **no write was
made**. Redacted as elsewhere.*

### What was owed, and what it said

The previous entry left one half of the tunnel question derived rather than read: that `s3control`, holding
no interface endpoint in this VPC, would leave by the IGW and be admitted by `aws:SourceIp` — the Elastic
IP. The event, from the first full run:

```
GetDataAccess       s3.amazonaws.com   sourceIPAddress 10.20.160.87   vpcEndpointId vpce-0cc3e139c1167ca83
GetCallerIdentity   (same session)     sourceIPAddress 10.20.160.87   vpcEndpointId vpce-0b3231af86fbedd72
```

The derivation was wrong. `GetDataAccess` presents the WireGuard host's **private** address and a
**gateway** endpoint id — one of the two the old `aws:SourceVpce` list carried. `s3-control.<region>
.amazonaws.com` resolves inside the ranges the `pl-s3` prefix-list route captures, so it takes the S3
gateway exactly as an S3 call does; "no interface endpoint" says nothing about the IGW, because the gateway
route matches a prefix list rather than a hostname. The first hedge this repository wrote, before the
derivation replaced it, had said so.

`GetCallerIdentity` from the same session carries the same private address with a different id,
`vpce-0b3231af86fbedd72`, the STS interface endpoint. Two doors, one session, and neither is the Elastic
IP.

### The consequence that outlives the correction

Only `sts` ever needed the swap. The vending calls were admitted by the old list all along, so a client
that never called STS would have run on the unchanged policy. What made the path fail was a convenience —
the library asking STS for the account id `s3control` requires — and that is now memoised for this reason,
written down one sitting before it was justified by the reading.

### An unplanned negative control

The same query shows this session's own calls: `Infra … 177.12.8.141 … (no vpcEndpointId)` — the same API,
off the tunnel, from a home address, carrying no endpoint key at all. Three paths in one listing: interface
endpoint, gateway endpoint, and plain internet. That is the whole of `DenyControlPlaneOffVpn`'s condition
space, read from one command.

### A trap for the next reader of this trail

`GetDataAccess` is an event NAME shared by two services. The same lookup returned rows from
`lakeformation.amazonaws.com` (2026-08-20, sourced `athena.amazonaws.com` and `glue.amazonaws.com` — the
LF vending call behind a query) beside the `s3.amazonaws.com` one that belongs to Access Grants. Filter on
`eventSource`, or read two unrelated mechanisms as one.

### Files

Three plus this log, all of them corrections of a sentence written hours earlier:
`terraform-live/{sandbox,development}/foundation/persona-vending.tf` (the second bullet now reads the
measurement and says plainly that the prediction it replaces was wrong), `s3-read-write/README.md`.

Owed after this sitting: nothing from this thread — the tunnel question is closed in both halves. What
remains is the estate's: passes 3/5 + 5.1, 4.2's measurement half, 4.3's friction reading, open question
22, and the user's `f4734dd`.

---

## 2026-08-26 — The stage read back against the live account: OQ 21 answered, and `US-8` caught reading part of its subject

*Provenance: **this entry is Claude's**, written on the user's request at the end of the sitting. **Every
AWS call was a READ** — `./aws/studio.py`, `iam get-role`/`list-attached-role-policies`/`get-policy-version`
under `awsds-infra-sandbox-1`, one `s3api list-objects-v2`, and `./scripts/down-studio-apps.py --dry-run`,
which writes nothing in that mode. Nothing was applied, attached, provisioned or deleted. The user signed
in as the infrastructure user at the start and authorized, in one sentence, "do what does not depend on
me"; the SCP decision this sitting sets up is explicitly **not** taken here. Redacted as elsewhere.*

### Why the sitting happened

Three questions, each one narrower than the last: what `awsds-sandbox-derived` is for, whether anything is
using it, and then — after the answers — an analysis of where the plan stands and what Stage 6 still owes.
The third produced a work list, the user authorized the half of it that needs no browser, and the rest of
this entry is that half.

### The opening reading: Stage 5's object rather than this stage's

`awsds-sandbox-derived` holds 8 objects, ~800 bytes, all under `results/` — four CSVs and four
`.metadata`, timestamped 2026-08-20T00:42–01:20Z. That is what Stage 5 pass 4d's log recorded, one listing
later and from a different hand, so the inventory reproduces. `derived/${aws:userid}/` and `scratch/` have
never held an object. It is logged here rather than in the Stage 5 file because it is this sitting's act,
and because the sentence it settles is a Stage 6 one: the SMUS project path is a different bucket
(`awsds-sandbox-smus-projects`), so nothing pass 3 built writes into the derived zone, and the zone's only
producer remains the enforced Athena workgroup.

### The status reading: `./aws/studio.py`, 0 FAILED, and one row that closes an owed item

| Reading | What it says |
|---|---|
| the domain | one, V2, in Data Governance; owned nowhere else, seen by both members |
| blueprint configurations | 11 per member, all inside decision 5's category 1; **none** in the domain account |
| project profiles | both `ENABLED` |
| runtime | one SageMaker AI domain, Sandbox only: `VpcOnly`, idle `ENABLED/60min` |
| **running apps** | **zero** |
| projects | one, `eighth-experimentation`, `ACTIVE` |

The zero closes the owed table's off-VPN-probe teardown row: nothing meters hourly, which is what that row
was waiting to confirm. The reading also carries a negative that matters more than the passes —
`engineering` has never been provisioned in Development, so `US-8` reads `note` there and pass 3 is
half-done rather than pending.

### OQ 21, measured

The question prescribed the reading at 1.5 and could not take it there — no blueprint-authored role existed
until 2026-08-22. Taken now, against everything the Tooling stack left behind: five roles, eleven
AWS-managed documents, and not one inline policy anywhere, so *"AWS's own policy authorship"* is the whole
of the surface, as the question predicted.

| Verb | In AWS's authorship? | Why a blanket deny is off the table anyway |
|---|---|---|
| `AddPolicyGrant` | absent | our own `grants.tf` calls it from inside each member (known since 2026-08-22) |
| `RemovePolicyGrant` | absent | idem, on `terraform destroy` |
| `DeleteEnvironmentBlueprintConfiguration` | absent | a `sagemaker/` slice's own destroy calls it — the product break is **ours** |
| `GetDomainExecutionRoleCredentials` | **PRESENT** | `SageMakerStudioProjectUserRolePolicy` v74, `Sid` `DataZoneUserPermissions`, scoped to `arn:aws:datazone:*:*:domain/${aws:PrincipalTag/AmazonDataZoneDomain}` — **every project role holds it** |

All four are "recorded ceiling, no blanket deny" — outcome (b) of the question's own menu — but by two
mechanisms worth keeping apart, because they fail differently: three break *this estate*, one breaks *the
product*. A principal-conditioned deny stays expressible and would reach nothing — the persona sets carry
no `datazone:` action outside `policies-approvers.tf`, so it would be attached and never exercised
([Lesson 20](../plan/lessons.md)). The decision is the user's and is left open; the recommendation on
record is to write the ceiling down and attach nothing.

Two riders the same reading produced, neither of which moves the answer. The widest `datazone:` reach in
the account is not on the user role: `SageMakerStudioProjectRoleMachineLearningPolicy` grants
`datazone:*Compute*`, `CreateAsset*`, `List*` and `Search*` on `Resource: "*"` — unscoped by domain, unlike
the statement beside it. And the project role's S3 reach is **principal-tag-shaped**, not path-shaped:
`${aws:PrincipalTag/DomainBucketName}/${aws:PrincipalTag/AmazonDataZoneDomain}/${aws:PrincipalTag/AmazonDataZoneProject}/*`
— which is *why* the bucket name is free. The `*/dzd*/<project>/` shorthand this repository wrote on
2026-08-22 belongs to the **provisioning** policy's `GetS3GenAI` statement, a different document; the
conclusion it supported is unaffected, and was proven behaviourally anyway.

### US-8 was reading one of the stack's three roles

The check discovered its subject by **name** — `datazone` — and the stack provisions three roles per
project: `datazone_usr_role_<project>_<env>` and two `AmazonBedrock*Role-<project>-<env>`. All three carry
`awsds-sandbox-project-boundary`, so the check reported `pass` about a third of its own subject and nothing
looked wrong.

The sharp edge is ahead rather than behind, which is why this is worth the fix and not just the note:
AWS's Tooling template leaves its two conditional EMR roles with no permissions boundary — recorded on
2026-08-22 as a qualification — and those match neither name pattern. The day
`createEmrResourceInTooling` turns true, the old filter would have said `pass` beside two unbounded roles.

Discovery now uses **the service's own stamp**: the tag `AmazonDataZoneDomain`, measured present on all
three. The name match is kept as an OR so an untagged `datazone*` role is still reported rather than
dropped, and the candidate set is bounded by IAM **path** — `/aws-service-role/` and `/aws-reserved/`
excluded, which is not a name filter in disguise: a service-linked role is created by a service for itself
and a blueprint cannot provision one. Cost: ~14 `GetRole` calls per account instead of ~33. Reads
`all 3 blueprint-provisioned role(s) bounded (3 found by tag)`; section 6 gains a `FOUND BY` column.
Battery re-run **0 FAILED**.

This is the second instrument defect this one check has produced — [Lesson 30](../plan/lessons.md) on
2026-08-22 (`iam list-roles` omits `PermissionsBoundary` by documented contract), [Lesson
31](../plan/lessons.md) today (a check inherits the scope it was written in). Both were invisible while no
project existed, and both surfaced only because something else was being read.

### OQ 22 happened, four days after it was raised

Re-reading the four documents that question names: `SageMakerStudioProjectProvisioningRolePolicy` is at
**v82**, not the **v81** written into OQ 22 and into `terraform-modules/sagemaker-prereqs/s3.tf:15`. The
other three are unmoved (v74, v42, v9). The diff is two hunks, both widenings:
`+cloudformation:UntagResource` beside `CreateStack`/`TagResource` on `stack/DataZone*`, and `SMAppDelete`
becoming `SMApp` — gaining `sagemaker:CreateApp` and `AddTags`, resource widened from four literal app-type
ARNs to `arn:aws:sagemaker:*:*:app/*`, the `AmazonDataZoneProject` tag condition kept. `GetS3GenAI` is
byte-identical, so the claim resting on it stands **this time**.

What the occurrence settles is the question's premise rather than its scope: a revision landed inside four
days, and the estate learned about it because a human opened the document for an unrelated reason. Scope,
storage and procedure are still the user's to decide; the frequency argument is no longer hypothetical.

### Step 8.2 was done and the stage file did not know

`scripts/down-studio-apps.py` has had its body since `83fc126` (2026-08-21) — it landed in the pass 0/1/2a
commit, not in pass 5, and the step still read as owed. Exercised read-only here:
`./scripts/down-studio-apps.py sandbox --dry-run` discovers `d-p6gthxc82ckg` and reports `no running app`,
exit 0; with `--spaces` it adds the line it would then act on. The discovery half is proven against a real
domain; the delete path needs a running app and stays 8.4's, in the same portal sitting as pass 3.

### What Claude told the user in this sitting that was wrong

Recorded because the log is where a correction survives, and because both are the same shape — a summary
built from the plan's prose rather than from the repository.

1. **Step 8.2 was listed as pending work** in the analysis handed to the user an hour earlier. It had been
   done for five days. The stage file said so nowhere, and the analysis inherited the stage file.
2. **The stage map said "7-15 not started"** and there is a Stage 16, whose passes 0-3 were applied the
   same day, before this sitting. It was missed because the index was read with a truncating filter — an
   instrument error inside an analysis about instrument errors. Stage 16 also leaves a Stage 6 residue this
   stage now owes a reading of: SMUS made itself a Lake Formation administrator in Sandbox, the seats were
   adopted in `consumer-data-v0.5.0`, and *whether a provisioning role should administer Lake Formation* is
   nobody's question yet.

### Files

Three plus this log: `aws/studio.py` (the US-8 discovery, the section 6 column and the reasoning beside
both), `docs/plan/open-questions.md` (OQ 21's measurement and OQ 22's first occurrence),
`docs/plan/stages/stage-06a-unified-studio.md` (the owed table's two rows, verification (v)'s widening,
step 8.2 marked done). Branch `claude/oq21-governance-verbs-us8-tag-discovery`, PR
[#45](https://github.com/felipenoris/AWS-DataScience/pull/45) — **the user merges**.

### Owed after this sitting

Unchanged by it, except where a row above closed one: pass 3's browser half (the `engineering` project, the
boundary's survival, and the governance-manager sign-in that verifications (xii), (xiii) and (xvii) share),
2.6 and decision 6 — which wait on 2.4's path measurement and were deliberately **not** written blind —
4.2's measurement half, 4.3's friction reading, design B entire, and the user's two open choices: INT-16's
fallback (i) versus recorded acceptance, and OQ 21's SCP. `EXC-06` — the `"*"` on Sandbox's DNS allow-list
— is still standing and still the user's.

## 2026-08-26 (evening) — Decision 6 asked where the prefixes go, the path reading answered something else, and the derived zone left the estate

**Whose hand:** the readings and every file in this entry are Claude's, on the user's authorization; the
**decision** is the user's, taken in chat after the reading; the **applies were run by the user** (the
session's tooling refused `terraform apply` to Claude), and the two failure outputs below are the user's
paste, verbatim.

### Why the sitting happened

Decision 6 — the derived zone's per-project prefix shape, project-first against family-first — had been
waiting since 2026-08-19 on one input: **what the SMUS project's S3 path actually looks like**
(verification (xviii)). Step 2.6 had been deliberately not written blind. The sitting opened to take that
reading and settle the decision, and closed with the decision **dissolved** and its subject removed from
the estate.

### The reading decision 6 was waiting for

Read read-only as `awsds-infra-sandbox-1` and `awsds-infra-data`. The path is
`<domain-id>/<project-id>/<scope>/` — no person grain anywhere, `shared/` and `dev/` the scopes. The bucket
held 73 objects / 494,825 B, `shared/` 68 of them, `dev/` five empty prefix markers. Encryption `aws:kms`
under `alias/awsds-sandbox-project`, `BucketKeyEnabled: true`, SSE-C blocked.

Three findings the step had not asked for, each of which changed something:

1. **A deleted project keeps its prefix, and nothing expires a current object.** Five project prefixes
   stood against one live project (`avhvbqn37ty7m8`); one orphan carried a complete `.git` tree (40
   objects) and an `Untitled.ipynb`. The house module gives the bucket versioning, a 90-day *noncurrent*
   rule and MPU abort — nothing touches a current object. **Open question 25** was raised for it.
2. **The project's own Athena workgroup is a fourth designed destination** —
   `workgroup-<project-id>-<environment-id>`, `EnforceWorkGroupConfiguration = true`, output
   `…/<project-id>/dev/sys/athena/`. The environment id was confirmed as the Tooling environment's through
   `datazone list-environments`, so the name shape is a reading rather than a guess. Decision 6's own
   pre-declared fourth-destination branch, fired by its own input.
3. **The Spark workgroup exists by design** and 1.6's SCP is the only thing making it inert.

### The user's revision: the SMUS project path is the derived zone

The reading put two designed destinations for the same class of data in front of the user — ours per
account, the service's per project — which is the second copy zone the enforced-location argument exists
to prevent, except both were designed. The user kept the service's: `awsds-<env>-derived` and
`awsds-<env>-athena` are removed, the project path is the derived zone, and decision 6 is dissolved (its
subject no longer exists). [D19](../plan/decisions/D19-derived-zone.md) carries the revision, with the six
practices re-read against the new home: (ii) per-principal prefixes withdrawn (no person grain;
attribution moves to Stage 11's data events), (iii) expiry open and currently absent (OQ 25 is now this
decision's expiry question), (vi) the CMK read control re-homed onto the project CMK.

One thing was measured before it was assumed, and it changed the shape of the removal: the account data
CMK does not die with the bucket — `awsds-sandbox-lake` (Stage 16, the same day) encrypts under it. So the
key stays, in Development standing empty and dated, and what leaves it is the persona statement: with the
derived zone gone, the only bucket under that key is the sandbox lake, which the persona reaches only
through vended, prefix-scoped credentials. Keeping `AllowDataScientistUseViaS3` would have left a
KMS-layer path around that vending door. The removal is a tightening rather than a leftover.

### What was written

`consumer-data-v0.6.0` (`buckets.tf` and `athena.tf` deleted, the persona statement out of `kms.tf`, four
outputs and three variables gone), both slice bumps under Recipe B's two-commit order, and six statements
out of `DataScientistAccess` — the set now carries no `athena:` action at all, and its rendered inline
policy went **10,151 → 7,573 bytes**. `DL-8`/`DL-9` were inverted into absence checks (FAIL until the
destroys land, deliberately), `DP-4` re-aimed at `*-smus-projects`. Roughly thirty files;
PR [#47](https://github.com/felipenoris/AWS-DataScience/pull/47), which contains PR #46's reading.

### The rebase, and a tag the runbook had already ruled on

#46 merged while #47 was open, so #47 was rebased onto `origin/main`. Git skipped #46's own commit as
already applied; the single conflict (this stage file's Status row) was resolved back to the validated merge
tree, and `git diff` of the pre-rebase tip against the new one came out **empty** — the check that a rebase
dropped nothing. `consumer-data-v0.6.0` then read `orphaned`, which
[`terraform-changes.md`](../plan/runbooks/terraform-changes.md) had already declared the **normal** outcome
of a rebase merge: do nothing, verify the *content* instead. Both tree hashes for
`terraform-modules/consumer-data` matched.

### The note covered Production and not Staging

The user asked why Production was excluded, having understood — correctly — that Production carries a
SageMaker runtime. It does (D17); what it does not carry is the **domain** (D28), so the re-homed *project*
path does not exist there and there was nothing to move into. The question then exposed a defect in what had
been written an hour earlier: the dated note sat on Stage 9's `production/data/` row **only**, and Staging is
in the same position — and is the worse half, because step 4.2 writes `awsds-staging-athena` as **enforced**
with *"results local"* and that location was never named anywhere, even before v0.6.0 removed the supply.
Lesson 14 in its classic form. D19 now says *the deployment targets*, and states why the argument that
settled the Interactive accounts does not carry: where the service builds nothing, ours is not a duplicate
destination but the only one.

### Open question 26: the promotion door exists in the blueprint, and it is empty

The user asked how work produced in the re-homed zone reaches Production, and said the SMUS tooling for it
was not clear. It was not clear because nothing had read it: `docs/SMUS.md` said *"S3 or Git"* from the
documentation and promised the console's real offer when step 1.5 ran, and 1.5 never recorded it. Read from
both project profiles (`get-project-profile`, the `Tooling` configuration's `resolvedParameters`):

| parameter | value | editable |
|---|---|---|
| `gitConnectionArn` | `""` | **false** |
| `gitFullRepositoryId` | `""` | true |
| `gitBranchName` | `""` | true |
| `isNewGitRepository` | `""` | true |
| `enableProjectRepositoryAutoSync` | `"false"` | true |

So the product does carry a project repository with an auto-sync flag, it is off, and the binding field is
not editable per project — a project cannot bring its own connection, the profile must carry one, and ours
carries none: **no project in this domain can have a project repository today**. It is also not an
either/or — the S3 path is full while every git field is empty. `docs/SMUS.md` §S3 item 2 was rewritten from
the reading (the 1.5 promise discharged there), and **open question 26** carries what it opens. Beside it,
`ListConnections` at project scope is denied to `InfrastructureAccess`.

### The applies: two landed, two refused, and the refusal is a finding

Planned by Claude, read, saved, and applied by the user in step 2.6's order. Each plan was 7 delete + 1
update per member, symmetric, touching no Lake Formation resource, no resource link and no
`DataLakeSettings` — and `prevent_destroy` did not block, because the `derived` sub-module left the
configuration and its `lifecycle` block went with it.

Landed: `identity/sso` (`0 add, 2 change, 0 destroy`; re-plan `No changes`), and both derived buckets are
gone — emptied first by hand, 8 versions in Sandbox and 4 in Development, every one an Athena result CSV
or `.metadata` sidecar from the 2026-08-19/20 verification, nothing authored by a person.

Refused, both accounts, identically (the user's paste):

```
│ Error: deleting Athena WorkGroup (awsds-sandbox-athena): operation error Athena: DeleteWorkGroup, https response error StatusCode: 400, RequestID: dd26bbea-f190-4bbf-9537-9d0d500b9532, InvalidRequestException: WorkGroup awsds-sandbox-athena is not empty
```

```
│ Error: deleting Athena WorkGroup (awsds-dev-athena): operation error Athena: DeleteWorkGroup, https response error StatusCode: 400, RequestID: c76477e9-637d-40a6-bfb4-88c26877bcfd, InvalidRequestException: WorkGroup awsds-dev-athena is not empty
```

"Not empty" was measured rather than assumed, and it is not what the phrase suggests. Named queries: 0 and
0. Prepared statements: 0 and 0. Query executions: **4 and 2** — the Stage 5 verification's own `SELECT 1`
and `SELECT * FROM curated.sample_trades LIMIT 10`, from 2026-08-19/20, the same queries that wrote the
CSVs deleted an hour earlier. `DeleteWorkGroup` counts query *history* as contents, and unlike a named
query there is no API that deletes a query execution: the history ages out on Athena's own 45-day clock and
cannot be emptied by hand. The only door is `RecursiveDeleteOption`.

That door cannot be reached from here, which is the reusable half. Terraform exposes it as `force_destroy`
on `aws_athena_workgroup` — a *configuration* argument, and the resource left the configuration in
`v0.6.0`. A destroy runs from the attributes in **state**, where the flag is `false`. So a destroy-time
flag has to be set in the configuration before the resource is removed from it: deleting the block and the
flag in the same version leaves the destroy unarmed, and the failure surfaces only at apply, after the
resources beside it are already gone. This is lesson-shaped and is not yet in `docs/plan/lessons.md`.

Closed in a second act, the same night. Both workgroups deleted with `--recursive-delete-option` (the
user's hand), then both `data/` slices applied — the aborted run had stopped before the KMS update, so
`AllowDataScientistUseViaS3` was still live on both key policies until this one landed. Read back after it:

- **Workgroups**: `awsds-sandbox-athena` and `awsds-dev-athena` gone. Sandbox keeps `primary` and the two
  SMUS project workgroups — the enforced `workgroup-<project>-<environment>` that is now the derived zone's
  writer, and the Spark one 1.6's SCP makes inert. Development keeps `primary` alone.
- **Key policies**: `AllowDataScientistUseViaS3` is gone from both. Sandbox's `alias/awsds-sandbox-data`
  carries `EnableKeyAdministrationInThisAccount` + `AllowSandboxLakeAccessRoleViaS3` — the sandbox lake, the
  measured reason the key survived. Development's carries the administration statement alone: the
  no-consumer branch, standing empty and dated rather than deleted.
- **Buckets**: both gone. Re-plan: `No changes` on all three slices — `sandbox/data`, `development/data`
  and `identity/sso`.
- **`./aws/datalake.py`**: `DL-8` *"no `awsds-*` workgroup — the removed design staying removed"* and `DL-9`
  *"no `*-derived` bucket on any consumer"* both `pass`. The absence checks written the same day now measure
  the absence they were written for.

### A sweep after the merge, and it caught the same defect three more times

Asked whether anything left on the stage's owed list was executable rather than decidable, Claude ran
`make check-ou` — OK, the one gate that needs a live session — and then swept every tracked file for prose
still describing the removed objects as live. Four places, and three of them were this sitting's own work:

- **`docs/SMUS.md`'s working-storage table** still listed both destroyed objects as present, and its
  closing paragraph still posed decision 6's question — *"a project workgroup writes into the project path
  … unless Stage 6 step 2.4/2.6 measures that the location can be repointed"* — ending **"Record that
  answer here when it returns."** The answer had returned the same evening, from the same sitting that
  left the sentence standing. The two rows are struck as record, the answer is written where the file
  asked for it, and two claims retire with their subject: the pass-4c scoping of the persona's Athena
  family (there is no persona Athena family), and *"whether the two query paths stay parallel or
  converge"* (there is one path).
- **Stage 11 in two places** — the internal-access analyzer's resource map (2.1.3) and the
  monitored-resource decision (item 3) — still named `awsds-<env>-derived`, both missed while the same PR
  updated that stage's Macie scope and trail map. Lesson 14 for the third time in one sitting, after the
  Staging note and OQ 25's stale bullet.
- **This stage's own Status row** still read *"applies owed to the user"* an hour after they were applied,
  and step 2.6 described `awsds-dev-derived` as "(never written)" — an unmeasured claim written into a
  procedure and contradicted by the reading taken before the delete (4 versions, not none: the same
  verification queried from Development too). Both corrected; 2.6 now carries the fourth act and the
  `force_destroy` finding at the point of use.
- **Stage 5's step 9** describes two objects that no longer exist. Its text stays as the record of what
  that stage built, under a dated marker, and its `GetBucketLocation` contrast pair is flagged as no longer
  reproducible as written — the account-owned, LF-ungoverned bucket it leaned on is gone, and
  `awsds-sandbox-lake` is the one that could replace it.

The pattern is the third distinct instance in one day: a revision updates the files it is thinking about
and misses the ones that merely mention its subject, and the miss survives review because those files
still read as fluent, current prose.

### Files

`docs/plan/decisions/D19-derived-zone.md` (the revision) and `D31-approver-read.md`;
`docs/GOVERNANCE.md`; `docs/SMUS.md`; this stage file (Status, step 2.6 re-cut, decision 6 dissolved,
(xviii) answered, (xix) re-homed); `stage-09` (both deployment-target rows and step 4.2), `stage-11`,
`stage-14`; `docs/plan/open-questions.md` (OQ 25 raised then corrected, **OQ 26** added);
`terraform-modules/consumer-data/` (`v0.6.0`) and its README; `terraform-live/identity/sso/` and both
`data/` slices; `aws/datalake.py`, `aws/dlp.py`, `aws/deploytargets.py`, `aws/sandboxlake.py`;
`scripts/tfhygiene/{backend,layers}.py`; `conventions.md` §6, `architecture.md`, `ORGANIZATION.md`,
`institutional-delta.md`, `cost-model.md`, `PRICING.md`, `aws/INDEX.md`, `terraform-live/README.md`,
`README.md`, `CLAUDE.md`. Branch `claude/derived-zone-rehomed-to-smus`, PR
[#47](https://github.com/felipenoris/AWS-DataScience/pull/47) — **merged 2026-08-27**. The post-merge
sweep above adds `docs/SMUS.md` (the working-storage table), `docs/plan/stages/stage-11-dlp.md` (2.1.3 and
item 3), `docs/plan/stages/stage-05-data-foundation.md` (step 9's marker and the contrast-pair note), this
stage file (the Status row, 2.6's head, its step 1 and its closing note) and both `data/` slice comments,
on branch `claude/stale-prose-after-the-removal`.

### Owed after this sitting

Nothing from the removal itself — it closed the same night, and `docs/AWS_STATE.md` and `CLAUDE.md`'s two
rows were brought to the measurement rather than left describing the old shape. One question survives it:
whether the `force_destroy` finding becomes **Lesson 44**, which is the user's to say. Unchanged by this
sitting: pass 3's browser half, 4.2's measurement half, 4.3's friction reading, design B entire, INT-16's
fallback (i) versus recorded acceptance, OQ 21's SCP, OQ 24, and `EXC-06`. New and the user's: **OQ 25**'s
numbers and **OQ 26**'s first bullet.

## 2026-08-29 — Read back for what the stage still owes: everything reproduces, one instrument reads past its control, and one stage-file conclusion is superseded in code

*Provenance: **this entry is Claude's**, written on the user's request in the same sitting. **Every AWS call
was a READ** — `./aws/studio.py`, `make status` (a `terraform show -json` per `[E]` slice plus one
`ec2 describe-instances`), one `s3api list-objects-v2`, two `ecr describe-images` and one
`sagemaker describe-domain`. Nothing was applied, provisioned, attached or deleted. The user signed in as
the infrastructure user and asked what Stage 6 still owes; the answer was assembled from the plan files
first and then measured against the account, and this entry is the measured half. Redacted as elsewhere.*

### What reproduces, with no apply in between

`./aws/studio.py` — `0 FAILED`. The domain, 11 blueprint configurations per member and none in the domain
account, both project profiles `ENABLED`, one runtime (`d-p6gthxc82ckg`, `VpcOnly`), zero running apps, one
project (`eighth-experimentation`, `ACTIVE`), and `US-8` `all 3 blueprint-provisioned role(s) bounded (3
found by tag)` — the 2026-08-26 discovery fix reproducing on the same three roles. In Development `US-8` is
still `note` and section 4 is still `(none)`: no SageMaker AI domain, no blueprint-provisioned role, no
project there, so pass 3's second half is absent from the account rather than merely unrecorded.

### The readings about the owed list rather than about the checks

| Reading | What it settles |
|---|---|
| `registered SageMaker images: (none)` in **both** members | 5.1 / INT-17 is at zero, measured. The `*/dev-env/` slices do not exist and `RANKS["dev-env"]` does not exist — and now neither does any registration some other mechanism could have produced |
| `make status`: every `[E]` slice `down`, VPN host `stopped`, **0.0000 USD/h** | nothing is burning — and no DNS Firewall exists in either Interactive account at this moment, which the last section turns into a finding |
| `ecr describe-images` on both Production repositories | `default-v0.1.0` in each, pushed 2026-08-22: 5.0's artifact survives and 5.1 has something to register |
| five project prefixes under the domain id against one live project | **four orphans**, the same count as 2026-08-26 and including the `.git`-carrying `ddjgwl1ebyhcb4` that entry named — OQ 25's magnitude is not growing, because nothing has been created or deleted since |

### 8.1 is delivered end to end, and its instrument reads past the control

`describe-domain` on the provisioned domain returns the whole block, not the two fields the check quotes:

    LifecycleManagement       ENABLED
    IdleTimeoutInMinutes      60
    MinIdleTimeoutInMinutes   60
    MaxIdleTimeoutInMinutes   120

The ceiling is on the runtime and it is the declared one (`max_idle_timeout_minutes`, default 120), so
1.5's non-editable Tooling parameters reach the provisioned domain with the ceiling intact. Step 8.1's
enforcement half is therefore done and measured; what step 8 still owes is whether the shutdown fires
(verification (x)) and 8.4's lifecycle proof.

`US-7` reads none of that. It composes its detail from `LifecycleManagement` and `IdleTimeoutInMinutes`
alone and reports `ENABLED/60min` — the default, which a project member may change — while
`MaxIdleTimeoutInMinutes`, the field step 8.1 names as *"the admin ceiling the user cannot raise"*, sits in
the same API response and is never looked at. The check would read `pass` on a domain whose ceiling had
been raised to a day, or removed. This is the third instrument defect this stage has produced — after
`US-8`'s documented `list-roles` boundary omission and `US-8`'s name-scoped role discovery — and it is the
same shape: `pass` reported about a subset of the check's own subject. Not fixed in this sitting: the
request was for the record, and the edit is named here so it is not rediscovered.

### The one thing that is not a reproduction

`vpc-egress-v0.4.0` — `firewall_domain_redirection_action` as a module input, both Interactive slices
passing `TRUST_REDIRECTION_DOMAIN` — is pinned by `sandbox/egress/main.tf` and `development/egress/main.tf`,
argued at length in the module's own `dns-firewall.tf` comments and carried by `AWS_STATE.md`'s `EXC-05`,
and appears nowhere in this log and nowhere in the stage file. Both slices are down, so it has no deployed
instance: the flip is code, and no session has met it.

What that costs is not the tag but the sentence the tag supersedes. Step 4.1 records, as 4.3's result and
as *"a measured input for step 6.1"*, that "under design A there is no path for pip downloads, cargo,
rustup, CRAN, apt or ECR Public", and the Status row repeats it. That describes `v0.3.0`. Under the pinned
code it is expected false — `EXC-05` says so in the other direction — so an executor planning 4.3's
friction reading or 6.1's comparison out of the stage file would weigh design A against a ceiling the code
has already removed and nobody has yet observed. The repair is a stage-file edit and waits for the user
like any other; what is recorded here is that the divergence exists, and which side is stale.

One second-order note from the same reading, the same tense error a level down: `EXC-05`'s closure and
`EXC-06`'s wildcard both describe a Sandbox allow-list that does not exist right now — the slice is `[E]`
and it is down. Neither entry is wrong about what the code says; both are written in a tense the `[E]`
lifecycle does not hold.

## 2026-08-30 — The repairs the previous entry named were authorized and made, and a third staleness turned up

*Provenance: **this entry is Claude's**, written on the user's request in the same sitting, and it amends
the entry above rather than adding a finding: that entry closes with "not fixed in this sitting" and "the
repair waits for the user like any other", and both sentences stopped being true here. The user authorized
the fixes in one line ("pode corrigir os erros que você encontrou"). **The only AWS call was one READ** —
`./aws/studio.py`, re-run to prove the first repair. Nothing was applied, provisioned or deleted. Nothing
is committed. Redacted as elsewhere.*

### `US-7` reads the ceiling

`aws/studio.py` now takes `MaxIdleTimeoutInMinutes` out of the same `describe-domain` response it was
already parsing, as its own value rather than folded into a display string, and `US-7` gained a second
failure branch: shutdown not `ENABLED` fails as before, and `ENABLED` with no ceiling fails too — the case
that read `pass` for a week. Section 4's `IDLE SETTINGS` column carries the number, so a raised ceiling
shows in the diff two runs make, which is how INT-15 is already measured.

The number is reported and never asserted. A threshold hard-coded here would be a second copy of
`max_idle_timeout_minutes`, which is declared once in `data-governance/governance/variables.tf`
([Lesson 33](../plan/lessons.md)). What the check owns is that the control exists; what its value should
be is the profile's, in the slice where it is set.

Re-run against the account, same sitting: `US-7` `pass — ENABLED/60min ceiling=120min`, 0 FAILED, and
nothing else moved (the same domain, the same 11 configurations per member, the same three bounded roles,
zero apps, Development still `note`). The ceiling was there all along and the instrument now says so; the
defect was never in the estate.

### The stage file: the CDN conclusion marked superseded, in place

Step 4.1's header stopped claiming Sandbox carries the firewall (both slices are down, both pin `v0.4.0`,
and what the accounts last held is not what the code declares), and a block under the consequence paragraph
records the supersession without deleting what it supersedes: chain evaluation was the API default,
`v0.4.0` makes it a module input, both Interactive slices pass `TRUST_REDIRECTION_DOMAIN`, the CDN
namespace stays shut because the trust is one query transaction, a listed hop becomes a widening, and the
six ecosystems are **expected** to have a path.

Expected, written down before the apply so the apply can contradict it — the shape 4.2's `datazone` removal
used. Two consequences are written where the executor meets them: 4.3's friction reading is owed under
`v0.4.0`, and its 2026-08-23 sitting is the record of the mechanism rather than the standing answer to what
a data scientist can install.

### The third one, found while editing the second

The Status row's `datazone` clause still read *"code-only, the prediction owed at the next `make up`"* —
four days after that `make up` happened and both halves were measured (2026-08-26; the step body has
carried the record since). Corrected, along with *"4.1 is applied in Sandbox and revised twice"*, which is
now three revisions and a slice that is down.

All three are one defect with one address: the Status row summarising step bodies that moved without it.
Two of the three were found only because something else was being edited nearby — the same way the Lake
Formation admin seats surfaced from an unrelated plan ([Lesson 31](../plan/lessons.md)'s neighbour). The
row is long, it is read first by anyone planning a pass, and nothing mechanical checks it against the
bodies it summarises. Recorded here rather than turned into a rule: the gate that would catch it does not
exist, and inventing one on the strength of three occurrences is a bigger claim than the evidence carries.

---
## 2026-11-21 — Unified Studio's resource blueprints read against the domain, and the instruments for their controls

*Provenance: **this entry is Claude's**, written in a session of its own: the user reported a project's new
*Resource blueprints* page (*"O SMUS agora tem um menu "Resource blueprints""*) and answered *"Sim,
começar"* to the adjustments Claude proposed. Reads only, as the infrastructure user through
`awsds-infra-data`, `awsds-infra-sandbox-1`, `awsds-infra-staging`, `awsds-infra-prod` and
`awsds-infra-identity`; nothing applied. The controls it reads, the blueprint configurations and their
grants, are this stage's (step 1.7, `grants.tf`), and 6d's log is a peer session's while §N.9's day 1 runs.
Times are UTC.*

- **[Claude] The release**, read 2026-11-20 from AWS's release notes, the What's New post, the admin guide's
  overview and the four pages under it, the user guide's page and botocore 1.44.8 (2026-11-20 21:09): a
  project's *Resource blueprints* page lists its environments and deploys a blueprint from a gallery, which
  a blueprint authorization grant decides, as the configuration's provisioning role. `SMUS.md` §Resource
  blueprints and `upstream-releases.md` carry it.
- **[Claude] The domain**, read before 02:48: 24 managed blueprints, unchanged; five profiles and ten
  projects, each project with a profile and none in the `ADMIN` category; 19 configurations, each naming its
  account's `awsds-<env>-smus-provisioning` and holding one `CREATE_ENVIRONMENT_FROM_BLUEPRINT` grant,
  `CONTRIBUTOR` on the root domain unit, children excluded. The root unit has no child, no `CREATE_PROJECT`
  grant and four `CREATE_PROJECT_FROM_PROJECT_PROFILE` grants; no account holds a `ToolingLite`
  configuration. `ListPolicyGrants` refuses the type on a domain unit, *"EntityType: DomainUnit is not
  applicable for PolicyType: CreateEnvironmentFromBlueprint"*; a configuration's grants are read on
  `ENVIRONMENT_BLUEPRINT_CONFIGURATION` with `<account-id>:<blueprint-id>`, the configuration's own account.
- **[Claude] `US-14`** in `./aws/studio.py`, with section 3's `GRANTS` column: each configuration's grants
  read in its own account and judged against `grants.tf`'s one grant (`INV-24`). The run ending 03:32:18
  read it passing on 1 configuration in Data Governance, 14 in Sandbox and 2 in each target, *"0 check(s)
  FAILED."*; its exit 1 is the persona profiles', whose session holds no token. On synthetic grants the
  judge failed every other shape: a second grant, `OWNER`, children included, another unit, one project, a
  user-created designation, a user principal, and none.
- **[Claude] `make status`** (`scripts/slices.py`) lists in every account the EMR Serverless applications
  `STARTING`, `STARTED` or `STOPPING` and the OpenSearch Serverless collections in any status but `DELETING`
  and `FAILED`, each unpriced and making the total a floor. The run at 03:35 read none in the five accounts,
  beside a peer sitting's hub, `sandbox/egress`, `sandbox/probes` and four Studio apps in Sandbox. On canned
  listings an application `STARTED` and collections `ACTIVE` and `UPDATE_FAILED` printed, `DELETING` and
  `FAILED` did not, and a refused listing took the `UNREADABLE` path.
- **[Claude] The records**: `INV-24`; `aws/INDEX.md`; Stage 17 9.6 and the waiting list's gallery reading;
  Stage 21 2.4 and 2.9; `SMUS.md`'s `ToolingLite` row and §Resource blueprints; `promotion.md` §R; the
  `Makefile`'s help.

## 2026-11-21 — The gallery read in `app-ml-dev`, and `S3Bucket` measured in `test-experimentation`

*Provenance: the gallery's list is **the user's** reading, quoted as written; **the rest is Claude's**, in
the session of the entry above. The user answered *"Pode seguir com o item 4"* to Claude's proposal to read
`S3Bucket`'s template and deploy a bucket in `test-experimentation`. Claude created two `S3Bucket`
environments there and deleted them, and the bucket the first left, as the infrastructure user through
`awsds-infra-sandbox-1`; that role is a contributor of `test-experimentation` through its group profile
(`SUP-159`). The peer session running §N.9's day 1 was told before the first write and after the last.
Times are UTC.*

- **[The user] The gallery**, in `app-ml-dev`: *"Aparecem na lista de blueprints "SageMakerAIDomain" e
  "Tooling", como já deployed. No botão "Deploy", ele abre uma janela com as opções: EMR Serverless,
  Lakehouse Database, MLflow App, S3 Bucket."*
- **[Claude] The forms**, read in the user's Chrome session, each dialog cancelled before *Deploy* and the
  list still holding the two deployments after the last. Each asks a name and a description, then:
  *Amazon EMR release* and *Permission mode*, `compatibility` (*"Data managed using full-table access"*) or
  `fineGrained`, for *EMR Serverless*; `glueDbName`, optional, for *Lakehouse Database*, the `DataLake`
  blueprint; `mlflowAppName` for *MLflow App*; and *Bucket name* for *S3 Bucket*, an editable box holding
  `amazon-sagemaker-` over *"Prefilled with the recommended prefix amazon-sagemaker. Must be 3 to 33
  characters."* The `experimentation` profile's default for that parameter is `changeme-project-bucket`.
- **[Claude] The template** `DataZone-Amazon-SageMaker-S3Bucket-prod-20250923` (5,749 bytes, last modified
  2026-11-21 01:19:23), read through its access point with a signed call: one bucket named by `bucketName`,
  `DeletionPolicy: Retain`, SSE-KMS when `kmsKeyArn` is passed and SSE-S3 otherwise, public access blocked,
  CORS for every origin, and a policy that denies calls without TLS and admits the role `executionRoleArn`
  names. `SageMakerStudioProjectProvisioningRolePolicy` v86, the provisioning role's one policy, grants the
  bucket's calls in Sid `S3Create` on `arn:aws:s3:::sagemaker-*` alone, `DeleteBucket` absent.
- **[Claude] A bucket named `sagemaker-awsds-probe-…`**: `create-environment` at 04:48:49, `ACTIVE` when
  polled at 04:49:59, the stack `CREATE_COMPLETE` with no service role. The stack's `kmsKeyArn` and
  `executionRoleArn` were the `Tooling` environment's `kmsKeyArn` and `userRoleArn`; the configuration names
  no key (`SUP-392`). Read at 04:50:21: SSE-KMS under `alias/awsds-sandbox-project`, `BucketKeyEnabled`
  false, `SSE-C` blocked; the four `AmazonDataZone*` tags beside CloudFormation's three; the template's
  policy, public access block and CORS; `BucketOwnerEnforced`; no versioning, lifecycle or logging. The
  project's nine connections were unchanged.
- **[Claude] The reach, simulated** with the bucket's and the key's policies and the organization's
  context: the project's user role was `allowed` `s3:PutObject`, `GetObject` and `ListBucket` by the bucket
  policy, and `kms:GenerateDataKey` and `Decrypt` through S3 by `SageMakerStudioProjectRoleMachineLearningPolicy`,
  `SageMakerStudioProjectUserRolePolicy` and the key policy; `app-ml-dev`'s role read `implicitDeny` on the
  three S3 actions, with and without the bucket policy. Without `aws:ResourceOrgID` in the context,
  `PutObject` read `explicitDeny` from the SCP `DenyS3ObjectWriteOutsideOrganization`.
- **[Claude] A bucket keeping the portal's prefix**: `create-environment` with `amazon-sagemaker-probe-…` at
  04:57:14, `CREATE_FAILED` at 04:57:49 with *"User:
  arn:aws:sts::<account>:assumed-role/awsds-sandbox-smus-provisioning/AmazonDataZoneEnvironmentDeployer-<account>
  is not authorized to perform: s3:CreateBucket on resource: "arn:aws:s3:::amazon-sagemaker-probe-…"
  because no identity-based policy allows the s3:CreateBucket action"*, and no stack left (`SUP-393`).
- **[Claude] The deletion**: both environments at 04:58:36, gone by 04:59:15. The first stack read
  `ProjectBucketPolicy` `DELETE_COMPLETE` and `ProjectBucket` `DELETE_SKIPPED`. At 04:59:56 the bucket stood
  empty, `aws:kms`, its four `AmazonDataZone*` tags kept and no policy, and the simulator gave both project
  roles `implicitDeny` (`SUP-394`). Claude deleted it at 05:00:15; `head-bucket` answered 404, and
  `test-experimentation` held its five earlier environments.
- **[Claude] The records**: `SUP-392` to `SUP-394`; `SMUS.md`'s `S3Bucket` row and §Resource blueprints, where
  the measurement leaves the blueprint in category 1; Stage 17 9.6; the waiting list's gallery row, which the
  user took; `upstream-releases.md`'s resource-blueprints row.

## 2026-11-21 — `US-15`, the buckets a deleted environment leaves, and the supplement reviewed

*Provenance: **this entry is Claude's**, in the session of the two entries above. The user answered *"Sim,
implementar"* to Claude's question whether to write a check listing the buckets `S3Bucket` leaves, and asked
during the work *"Revise se é necessário atualizar algo no AWS_SUPPLEMENT considerando o aprendizado com esta
sessão."* Reads only, as the infrastructure user through `awsds-infra-sandbox-1`, `awsds-infra-staging`,
`awsds-infra-prod` and `awsds-infra-data`; nothing created, changed or deleted. Times are UTC.*

- **[Claude] DataZone's answer to a non-member**, read by 05:22: `GetEnvironment` answered
  *"ResourceNotFoundException ... Environment not found"* for the two `S3Bucket` environments deleted at 04:58
  and for an id that never existed. It answered the same to Production's `InfrastructureAccess` on
  `test-experimentation`'s `SageMakerAIDomain` environment, which that session's `ListEnvironments` listed
  `ACTIVE` among the project's five, and to Sandbox's on `deploy-production`'s `Tooling`, listed the same way.
  Sandbox's session read the environments of six Sandbox projects (`SUP-157`).
- **[Claude] The listing**: in Sandbox, Staging, Production and Data Governance the tagging API listed 3, 4, 7
  and 7 buckets, each account's `list-buckets` count, none with an `AmazonDataZone*` tag. Every stack DataZone
  deploys, `DataZone-Env-<environment id>`, carries `AmazonDataZoneEnvironment`: 19, 3, 3 and 1 live. In
  Sandbox the tag is on 82 resources of nine types, Athena workgroups, Glue connections and databases,
  security groups, log groups, SageMaker domains, an MLflow app and schedule groups beside the stacks.
- **[Claude] What deleted environments left**: five log groups in Sandbox, `datazone-<project>-dev` of five
  projects no longer in the domain, four created on 2026-08-22 and 23 and one on 2026-11-18, 0 bytes each at
  3, 30 or 731 days. Each keeps its environment's `AmazonDataZone*` tags and CloudFormation's three; the
  first's `aws:cloudformation:stack-id` names a stack `describe-stacks` answers *"does not exist"* by that id
  (`SUP-174`).
- **[Claude] `US-15`** in `./aws/studio.py`: in each account, every resource carrying
  `AmazonDataZoneEnvironment` against the environments a live stack carries. A bucket whose environment no
  live stack carries is read again with `get-bucket-tagging` and failed (`INV-25`); a bucket S3 no longer
  holds or tags is a note, and any other resource is a note. On synthetic inputs an orphan bucket failed, and
  so did one whose second read was refused; a bucket whose stack lives and an account with nothing tagged
  passed; a bucket the index listed after its deletion or after its tag's removal passed with a note; a log
  group and an access point were noted; a failed listing left the account unjudged. The run of 05:30:03 read
  `US-15` passing in the four accounts, *"no bucket carries an environment's tag"* beside 19, 3, 3 and 1 live
  environment stacks, with the note naming Sandbox's five groups, and *"0 check(s) FAILED."*; its exit 1 is the
  profiles of identities whose session holds no token and the persona sets' `ListDomains` refusals. `US-10`
  read two running apps in Sandbox, a peer sitting's. The legend gained `US-14`, missing since 03:32.
- **[Claude] The domain's RAM share**, read at 05:32: version 14 of
  `AWSRAMPermissionsAmazonDatazoneDomainExtendedServiceAccess` is the default and the only `ATTACHABLE`
  version, the share still at 13. Version 14 adds `GetProjectProfile` and eight other actions; neither names
  `ListEntityOwners`, refused to Sandbox's session on the root domain unit at 05:36:31, *"because no
  resource-based policy allows the datazone:ListEntityOwners action"* (`SUP-360`).
- **[Claude] The supplement reviewed** against the sitting: `SUP-157`, `SUP-174` and `SUP-360` gain the
  readings above, and `SUP-008` the key policy the simulator evaluated for the probe bucket's reach (the entry
  above), refused as written with *"ResourceNames are not in a valid ARN format: *."*. No new id: the
  template's behaviours are `SUP-392` to `SUP-394`, the tagging API's S3 support is documented, and the CLI's
  Glue reading is a release fact (`upstream-releases.md`).
- **[Claude] The records**: `INV-25`; `aws/INDEX.md`; `SMUS.md`'s `S3Bucket` measurement;
  `upstream-releases.md`'s RAM share reading.

## 2026-11-21 — The domain's RAM share moved to version 14

*Provenance: **this entry is Claude's**, in the session of the entries above. The user answered *"Sim,
mover"* to Claude's question *"Movo o share RAM do domínio para a versão 14?"*, asked after the reading of the
entry above. The write ran as the infrastructure user through `awsds-infra-data` (`InfrastructureAccess`,
Data Governance), and the readings also through `awsds-infra-sandbox-1`, `awsds-infra-staging` and
`awsds-infra-prod`. The two peer sessions on this machine were told before the write and after the reading.
Times are UTC.*

- **[Claude] Before**, read by 05:45:20: the share `DataZone-EXTENDED_ACCESS-<domain id>-ORG-ONLY` `ACTIVE` and
  `ASSOCIATED` at version 13, no longer the default. The domain's resource policy held two statements, the
  organization principals' and one of 20 actions for `sagemaker.amazonaws.com`. Sandbox, Staging and Production
  were refused `GetProjectProfile` on `experimentation`, *"because no resource-based policy allows the
  datazone:GetProjectProfile action"*, and `ListEntityOwners` on the root domain unit in the same wording.
- **[Claude] The move**, 05:45:59: `aws ram associate-resource-share-permission --resource-share-arn <share>
  --permission-arn arn:aws:ram::aws:permission/AWSRAMPermissionsAmazonDatazoneDomainExtendedServiceAccess
  --permission-version 14 --replace --profile awsds-infra-data` answered `{"returnValue": true}`.
- **[Claude] Read back**: at 05:46:17 the association at version 14, the default, `lastUpdatedTime` 05:46:02,
  and the share's own `lastUpdatedTime` still 2026-08-21; the organization principals' statement held version
  14's 173 actions and no other, and the service principal's was unchanged. At 05:46:23 `GetProjectProfile`
  answered `experimentation` `ENABLED` in the three accounts, and `ListEntityOwners` stayed refused in the same
  wording (`SUP-360`).
- **[Claude] The records**: `SUP-360` and `SUP-157`; `upstream-releases.md`'s next reading; `catalog.md`'s
  designations paragraph.

## 2026-12-04 — `INV-24` and `INV-25` re-read after Data Governance's `Tooling` left the domain

*Provenance: **this entry is Claude's**, in a session another Claude session started for three readings the
documentation review of pull request #465 left stale in `docs/AWS_STATE.md`. Reads only, as the
infrastructure user (`InfrastructureAccess`) through `awsds-infra-data`, `awsds-infra-sandbox-1`,
`awsds-infra-staging`, `awsds-infra-prod` and `awsds-infra-identity`; nothing created, changed or deleted.
Times are UTC.*

- **[Claude] The run**: `./aws/studio.py` on the five profiles, 19:02:03 to 19:05:24, exit 0, *"all checks
  passed"*.
- **[Claude] `US-14`**: 14 configurations in Sandbox and 2 in each target, *"each holds the module's one
  grant: CONTRIBUTOR, root unit"*, and `US-3` *"no blueprint configured in the domain account"*: 18
  configurations, 19 on 2026-11-21. Data Governance's `Tooling` configuration and its grant went with
  `publishing/`'s apply of 2026-12-02, 21:56:48 to 21:57:27 (Stage 6f's log, 11.12 step 5).
- **[Claude] `US-15`**: *"no bucket carries an environment's tag"* beside 24, 3, 3 and 0 live environment
  stacks in Sandbox, Staging, Production and Data Governance, 19, 3, 3 and 1 on 2026-11-21; Data Governance's
  was `governed-lake`'s `Tooling`, deleted with the project on 2026-12-02. At 19:08:19 `s3api list-buckets`
  and the tagging API (`s3:bucket`, `us-west-2`) counted 3, 4, 7 and 7 buckets in the four accounts, none
  tagged `AmazonDataZoneEnvironment`.
- **[Claude] The note**: seven resources in Sandbox carry the tag of an environment no live stack carries,
  five `datazone-<project>-dev` log groups (`SUP-174`) and the flow `Q9HHV1YRRX` with its alias `TSTALIASID`,
  7.4b's flow app's (Stage 17's log). At 19:08:41 `bedrock-agent get-flow` answered *"ResourceNotFoundException
  ... Failed to retrieve resource type Flow because it doesn't exist"*, `list-flows` listed no flow, and the
  tagging API still listed both, 18 h 15 min after `DeleteFlow` at 00:53:18 (`promotion.md` §N.12.6 read the
  same at 15:28:07).
- **[Claude] The records**: `INV-24` and `INV-25`.
