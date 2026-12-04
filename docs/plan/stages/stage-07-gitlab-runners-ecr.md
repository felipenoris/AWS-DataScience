# Stage 7 — GitLab, Runners and ECR

| | |
|---|---|
| **Status** | **Done 2026-10-27**, the user's decision ([log](../../log/log-stage-07-gitlab-runners-ecr.md)): every decision taken and every verification answered. The stage left GitLab CE in Production's `VPC-SharedServices` (`production/tooling/` `[D]`, `gitlab.awsds.internal`, Pages on `*.awsds-pages.internal`, the release pinned by decision 10), its `[P]` anchors in `production/foundation/`, the internal CA in `production/pki/`, the build runner in `production/runners/` (`[E]`, raised by `make gitlab-up BUILD=1`), and `production/registry/`'s 5.b half: the pull-through cache and `awsds-prod-ecr-app-etl`, with the consumer map cut to Sandbox (decision 7). Identity Center is GitLab's sign-in through SAML, and the local administrator `felipenoris` its break-glass; the namespace `awsds/` holds the four persona groups, `app-etl` and `dev-env`. The buildbox retired into the build runner (6.5), and CodeArtifact has no consumer (decision 6). [`runbooks/gitlab.md`](../runbooks/gitlab.md) operates what the stage built. What recurs is dated in [`waiting-on-the-user.md`](../waiting-on-the-user.md): a GitLab backup before the newest leaves the bucket, and the leaves' re-issue by 2027-09-22 |
| **Prerequisites** | **[6c](stage-06c-networking-hub.md) passes 1-4**, met 2026-09-06: `VPC-SharedServices`, `awsds.internal` resolving in all five VPCs, the Sandbox↔SharedServices peering routing both ways, the proxy on `proxy.awsds.internal:3128`. **[6d](stage-06d-unified-studio-remainder.md)** for INT-09's clone, which needs a live Sandbox project. `production/registry/`'s 5.a half, applied at 6a |
| **Consumes** | [D8](../decisions/D08-gitlab-hosting.md), [D9](../decisions/D09-az-count.md), [D11](../decisions/D11-lab-lifecycle.md), [D12](../decisions/D12-budget-ceiling.md), [D14](../decisions/D14-supply-chain-account.md), [D15](../decisions/D15-tls-internal.md), [D20](../decisions/D20-staging-account.md), [D35](../decisions/D35-sandbox-cardinality.md), [D36](../decisions/D36-internal-pki.md), **[D38](../decisions/D38-single-egress-hub.md)** |
| **Proves** | [INT-09](../integrations.md) (the `git clone` from a Sandbox project over the SharedServices peering), [INT-13](../integrations.md) (CodeConnections against a private GitLab: no host can attach, 7.2, and the manual `git remote add` is the accepted path), [INT-19](../integrations.md) (the CA root on four client surfaces: the laptop, the `dev-env` image, the runner and GitLab itself) and [INT-21](../integrations.md) for GitLab and the runners, first exercised by the buildbox at 6c 5.8. **Supplies** [INT-02](../integrations.md)'s provider half, applied at 6a. INT-08 is Stage 8's |

*Read with [`docs/plan/conventions.md`](../conventions.md) §6 (naming, layout, `[P]`/`[D]`/`[E]`, the slice
tree), [`docs/NETWORK.md`](../../NETWORK.md) (where each host lands, its security group, what `NO_PROXY`
holds) and [`runbooks/gitlab.md`](../runbooks/gitlab.md), which operates everything below.*

---

## What this stage built, and where

Source control, CI, docs hosting and the artifact registries, private, in the Production account's
`VPC-SharedServices` (10.30.0.0/16), AZ `usw2-az1` (D9: the hub hosts and every endpoint set sit there, so
peering traffic stays in one AZ), with TLS from the internal CA, Identity Center as the sign-in, and no path
to the internet but the explicit proxy. There is no NAT anywhere, and this VPC's plane is the build plane,
`open`: any public name answers through the proxy and is logged, so an unlisted host is not a 403 here.

| Slice | What | Layer |
|---|---|---|
| `production/pki/` (new) | the CA root, its own KMS key, two leaves; the certificates published from one source, the leaf keys in Secrets Manager (2) | `[P]` |
| `production/foundation/` (amended) | GitLab's anchors: the objects and backup buckets, under `alias/awsds-prod-registry` since Stage 12 step 11.2.1 (`alias/awsds-prod-gitlab` before), the `gitlab-secrets.json` and runner-token containers (1.1) | `[P]` |
| `production/registry/` (5.b) | the pull-through cache, `awsds-prod-ecr-app-etl`, the consumer map cut to Sandbox (decision 7); 5.a was applied at 6a | `[P]` |
| `production/tooling/` (new) | the GitLab host, its data volume, the DLM snapshot policy, the role, the rendered `gitlab.rb` as an S3 object, the two DNS records (1.2-1.4) | `[D]`, stopped between sessions |
| `production/runners/` (new) | the build runner and its role, the buildbox's successor (6) | `[E]` |
| `production/egress/` (amended) | `vpc-egress-v0.17.0` for `no_proxy_all_groups`, `secretsmanager` added, the SageMaker pair dropped (1.7, decision 9) | `[E]` |
| Identity Center console, by hand | the custom SAML 2.0 application (3.1) | — |
| GitLab itself, by hand | the `awsds/` group, the persona groups, the repositories, the protected release tags (3.4-3.6) | — |
| `scripts/`, `Makefile` | `tooling` `[D]` and `runners` `[E]` in `layers.py`; `make gitlab-up`/`gitlab-down`; `ENV=production` leaving the hub to `hub-up`/`hub-down` (1.6) | — |

```mermaid
flowchart LR
    LAPTOP["Laptop · VPN<br/>trust: internal CA root"] -->|"git · browser"| GL
    subgraph NET["VPC-Networking (Production)"]
        SQ["Squid [D] · the only egress<br/>build plane: open, logged"]
    end
    subgraph SS["VPC-SharedServices (Production) · usw2-az1"]
        GL["GitLab CE · t4g.large · [D]<br/>gitlab.awsds.internal<br/>Pages *.awsds-pages.internal"]
        RUN["Build runner [E] · amd64<br/>instance profile · BuildKit rootless"]
        REG["registry/ [P]: ECR + cache · CodeArtifact"]
        S3["foundation/ [P]: objects + backup + secrets"]
        PKI["pki/ [P]: CA root · 2 leaves"]
    end
    SBX["Sandbox · Studio project"] -->|"clone/push over peering · INT-09"| GL
    GL --- S3
    RUN -->|"push (endpoint)"| REG
    RUN -->|"http_proxy · INT-21"| SQ
    GL -->|"http_proxy"| SQ
    REG -->|"pull · INT-01"| SBX
    PKI -.->|"root: laptop · image · runner · GitLab itself"| LAPTOP
```

Other files cite the stage by its passes:

| Pass | Steps | What | Closed |
|---|---|---|---|
| **0** | 5.a | the `base`/`dev-env` repositories, CodeArtifact, the key and the consumer policies | at 6a, 2026-08-21 |
| **1** | 1, 2, 5.b | the `[P]` anchors, the whole CA, `tooling/`, the cache and the application repository | 2026-10-12 |
| **2** | 3, 4 | SAML, the edition check, the groups and repositories, Pages | 2026-10-12; 3.5's memberships 2026-10-24 |
| **3** | 6, 7 | the build runner; the mirroring decision and INT-13 | 2026-10-12; 7.2 2026-10-25, INT-09's clone 2026-10-26 |
| **4** | 8 | the lifecycle, the rehearsed restore, the instruments | 2026-10-26 |

**Option preservation (D14).** The supply chain sits in Production for cost reasons, and D14's revision
trigger can fire, so a move to a Shared Services account stays a re-target, not a rewrite. What keeps it
cheap is the absence of same-account coupling: **(1)** the registries in their own slice, `registry/`;
**(2)** every consumer enumerated in the account map (`REGISTRY_CONSUMERS` in
`scripts/tfhygiene/backend.py`), even while the accounts share nothing but an id; **(3)** `tooling/` and
`runners/` read `foundation/` only through `terraform_remote_state` outputs that would survive a move,
`registry/` reads none, and `registry/` has its own KMS key, never the account default (`registry/kms.tf`).
The one coupling is GitLab's: its buckets, data volume and snapshots are under that key since Stage 12 step
11.2, read by alias in `foundation/`, so a GitLab moved without the registry re-encrypts them;
**(4)** `10.60.0.0/16` is reserved for the `shared` account. GitLab's own state (repositories, EBS, the
private name, the certificate) stays sticky: its move is a restore and a repoint, the path 8.2 rehearsed.

---

## Steps

### 1. Stand up GitLab CE — `production/tooling/` `[D]`, its `[P]` anchors in `foundation/`

GitLab CE Omnibus on a `t4g.large`, its bulky state in S3, its secrets in Secrets Manager, reached by name
over the VPN (D8, D14). The host is `[D]`, stopped between sessions, because rebuilding real state from
backup every session is the fragile path (conventions §5.1 rule 2); what must survive a rebuild lives in
`[P]` slices. The first boot is runbook §P, a session §U.

- **1.1** GitLab's `[P]` anchors in `production/foundation/` (`gitlab-anchors.tf`), applied 2026-10-12: the
  object-storage bucket `awsds-prod-gitlab-objects` (one bucket, a prefix per object type, GitLab's
  consolidated form), the backup bucket `awsds-prod-gitlab-backup` (versioned; current versions expire at 30
  days, noncurrent at 7), both under `alias/awsds-prod-gitlab` until Stage 12 step 11.2.1 moved them to
  `alias/awsds-prod-registry` (2026-12-02), and two secret containers,
  `awsds-prod-gitlab-secrets` and `awsds-prod-runner-token`, with no value resource, so no value enters
  Terraform state, and a `GetSecretValue` deny carved for the consuming role and `InfrastructureAccess`.
  They sit in `foundation/` because 8.2's rehearsal destroys `tooling/` and every session destroys
  `runners/`: an anchor survives the destruction of the slice it serves.
- **1.2** `production/tooling/`, applied 2026-10-12: a `t4g.large` on Amazon Linux 2023 arm64 in
  `usw2-az1`, Name tag **`awsds-prod-gitlab`** (the contract `./aws/supplychain.py` and `scripts/slices.py`
  read), no port 22, Session Manager only. The AMI and the user data are held by `ignore_changes`, since an
  SSM-resolved AMI replaced a `[D]` host at 6g and a replaced GitLab moves its address and its root volume
  (`SUP-308`). The data volume is a separate `aws_ebs_volume` at `/var/opt/gitlab` (50 GiB, 20 since Stage
  12 step 5.3), which a replaced instance re-attaches, beside a 12 GiB root; Data Lifecycle Manager
  snapshots it daily at 03:30 UTC, seven kept, and its description admits `[0-9A-Za-z _-]` alone
  (`SUP-065`). The security group admits HTTPS from three sources, the WireGuard host's group, the
  Interactive private tiers and the runners' group ([`NETWORK.md`](../../NETWORK.md)); the runners' group
  is declared here, so GitLab's rule never names an `[E]` object.
- **1.3** `gitlab.rb` is rendered from `tooling/`'s `gitlab.rb.tftpl` into
  `s3://awsds-prod-gitlab-objects/config/gitlab.rb`, outside every GitLab prefix (the backup bucket expires
  whole), and travels outside the user data: the user data of a `[D]` host runs at first boot only, so it is
  a small bootstrap held by `ignore_changes`, and a later change reaches the host through
  `awsds-gitlab-refresh` (decision 8, runbook §R). Comments stay out of the rendered file (Lesson 64). The
  blocks:
  1. `external_url "https://gitlab.awsds.internal"` with **`letsencrypt['enable'] = false`**: Let's Encrypt
     is on by default for an HTTPS `external_url` with no certificate and retries at every `reconfigure`,
     which fails on a `.internal` name (verification xii). The leaf pair is hostname-named,
     `/etc/gitlab/ssl/gitlab.awsds.internal.{crt,key}`, 644/600, the key read from its secret (2.4); the root
     goes into `/etc/gitlab/trusted-certs/`, which `reconfigure` rehashes (2.5).
  2. **The proxy, per component**: `gitlab_rails`, `gitaly`, `gitlab_workhorse` and `gitlab_pages` each take
     an `['env']` block with `http_proxy`/`https_proxy` = `http://proxy.awsds.internal:3128` and a
     `no_proxy` that is a dated literal in `tooling/main.tf`, copied from `production/egress`'s
     `no_proxy_all_groups` and compared with it by `SC-11` (the shape 6d decision 8 gave the image).
     `tooling/` cannot read that output at apply time: it is `[D]` and applied by hand, while `egress/` is
     `[E]`, and a destroyed slice's outputs fail the plan. Suffixes and literal addresses only, never a port,
     which GitLab documents as breaking DNS resolution for repository mirroring; on the `open` plane a
     missing name fails open, leaving by the proxy for the public endpoint with no error.
  3. The consolidated object storage on 1.1's bucket with `use_iam_profile = true`, no keys anywhere
     (principle 2), and `backup_upload_connection` to the backup bucket, which the consolidated form excludes.
  4. `registry['enable'] = false` (ECR is the registry) and `gitlab_rails['packages_enabled'] = false`.
  5. Pages (4.1).
  6. SAML (3.2).

  The instance role holds Session Manager, the two buckets and their key, the three secrets and the
  published certificates, nothing else. `gitlab_ce_version` pins the release the bootstrap installs
  (decision 10).
- **1.4** The two records in `tooling/`, `gitlab.awsds.internal` and `*.awsds-pages.internal`, carry the
  instance's primary private IPv4, which survives stop/start (verification i). Both zones are `[P]`, created
  at 6c pass 2.
- **1.5** The bootstrap (`user-data.sh.tftpl`, runbook §P step 3) restores `/etc/gitlab/gitlab-secrets.json`
  from 1.1's container before the first `gitlab-ctl reconfigure`, or reconfigures and pushes the generated
  file with `put-secret-value`: GitLab excludes the file from its own backups, and a backup restored without
  it cannot decrypt the database (verification ii). The script exports the proxy for itself, since
  cloud-init does not read `/etc/environment`; `dnf.conf` carries no proxy (`SUP-081`); the secrets come
  through `egress/`'s `secretsmanager` endpoint, so a first boot needs `egress/` up. The first boot of
  2026-10-12 measured two GitLab behaviours (runbook §P steps 7 and 10): a reconfigure run from cloud-init
  deadlocks on Omnibus's unit ordering (`gitlab-runsvdir.service` waits for `multi-user.target`, which
  waits for cloud-init; Chef gave up after 3600 s) until `gitlab.rb` sets `package['systemd_after'] =
  'network-online.target'`; and a readiness probe to the host's own name arrives from its VPC address,
  outside the monitoring allowlist, and reads `404`, so it connects over loopback.
- **1.6** The machinery, 2026-10-12: `tooling` `[D]` at rank 52, above `egress` (50), so `make gitlab-up`
  applies the endpoints before it starts the host (8.1), and `runners` `[E]` at 57, in
  `scripts/tfhygiene/layers.py`, with `DORMANT_HOST_NAMES` mapping the slice to the host
  `awsds-prod-gitlab`; `make gitlab-up`/`gitlab-down` (`--only tooling,egress,runners`). A GitLab session
  leaves the hub alone: `make up`/`down ENV=production` used to start and stop every Production `[D]` host,
  the hub's two included, and a `down` that stops the proxy blackholes every peer session's spoke. So
  `scripts/slices.py`'s refusal 6 leaves the hub pair to `make hub-up`/`hub-down`, and `ENV=production`'s
  own `up` checks the hub as a spoke's does (verification xiv). `slices.py` passes `-input=false` to `apply`
  and `destroy` (Lesson 47).
- **1.7** The applies ran 2026-10-12 as `awsds-infra-prod`, in the order `foundation/`, `egress/`, `tooling/`.
  `egress/` precedes `tooling/`: Session Manager does not work through an HTTPS proxy listener, so without
  the SSM endpoints there is no shell on the host, and the bootstrap reads its secret through the
  `secretsmanager` endpoint. `egress/` moved to `vpc-egress-v0.17.0` and gained `secretsmanager`; decision 9
  dropped the SageMaker pair.
- **1.8** The user took the first sign-in on 2026-10-12 (runbook §I steps 1-4): the initial password read in
  an SSM session once cloud-init is done (the agent reports `Online` before the user data finishes,
  `SUP-070`), and `root` renamed `felipenoris` and kept local, GitLab's break-glass when SAML breaks; step 3
  creates no other local account. A fresh instance turns on what nobody asked for (Lesson 17): sign-up,
  Auto DevOps, a `GitLab Duo` bot user and product usage data sent to `events.gitlab.net`. Runbook §I step 6
  holds the settings, set 2026-10-26, and the measurement.

### 2. Issue TLS from the internal CA — `production/pki/` (D36, D15, INT-19)

ACM cannot issue for `.internal` names and Private CA is over budget (D15), so the trust chain is the
project's own; a missed client surface fails as an opaque TLS error at `git clone` rather than as an access
denial. A re-issue and the root's check are runbook §C.

- **2.1** `production/pki/` generates the root through the `tls` provider, in its own slice, state file and
  KMS key, the private key never an output (D36 states the state-file custody trade). It reads
  `production/foundation/`'s state for the bucket the certificates are published into.
- **2.2** The slice was applied 2026-10-12 as `awsds-infra-prod`, under the state key `alias/awsds-prod-tfstate-pki`
  (created at Stage 2 step 3.4): an ECDSA P-384 root valid to 2036-10-09 and two P-256 leaves valid to
  2027-10-22, `early_renewal_hours` 720. The root's SHA256 fingerprint is in the log (D36 §5).
- **2.3** The root and the leaves' certificates are published from one source (INT-19, Lesson 14): SSM
  parameters under `/datascience/prod/pki/` (`ca-root-pem`, `leaf-gitlab-pem`, `leaf-pages-pem`; the
  `/datascience/` path because Parameter Store reserves `aws*`, `SUP-067`) and objects under the objects
  bucket's `pki/` prefix. The image build (2.6), the runners' user data (6.1) and GitLab's `trusted-certs`
  drop (1.3) read them, nothing pastes a PEM, and `SC-8` reads the leaves' expiry there, since decision 1
  imports nothing into ACM.
- **2.4** Two leaves, `gitlab.awsds.internal` and `*.awsds-pages.internal`, each at most 398 days (D15 note
  5). Each key is in a Secrets Manager secret, `awsds-prod-tls-gitlab` and `awsds-prod-tls-pages`, written
  by the slice (the one place a secret version exists in this repository) and read by GitLab's role at boot
  and at refresh, never in user data, which anyone holding `ec2:DescribeInstanceAttribute` reads.
  `proxy.awsds.internal` gets a leaf only if the proxy gains a TLS listener: Squid listens on plain `3128`.
- **2.5** The root on the four client surfaces: the laptop (the keychain, then `git`, `curl` and Python, each
  with a bundle of its own; runbook §C), the `dev-env` image (2.6), the runners' user data (6.1) and GitLab
  itself, `/etc/gitlab/trusted-certs/` followed by `reconfigure`. The proof is verification x.
- **2.6** `default-v0.6.0`, the house image carrying the root: `base`'s CA-install layer filled from 2.3's
  source (the PEM in `gitlab/awsds/dev-env/base/ca-certificates/`, built with `--build-arg
  CA_ROOTS_EXPECTED=1`, so a missing file fails the build instead of shipping an image that trusts nothing).
  The OS store is one of several: the distribution's conda Python and `/opt/awsds/venv`, `certifi`, conda,
  `git` and `curl` each carry a bundle, and uv reads the system store already (`UV_SYSTEM_CERTS=true`), so
  the layer points OpenSSL, `requests`, curl and Node at the system bundle, and the smoke test reads GitLab
  with curl, git and both Pythons. Built 2026-10-12 by a pipeline of `awsds/dev-env` on the build runner in
  about 16 minutes, the distribution pulled through the cache at about 35 MB/s against about 27 minutes
  through the proxy on the buildbox, and registered as Sandbox's image version 6 by
  [`dev-env.md`](../runbooks/dev-env.md) §B; the digests are in
  [`gitlab/awsds/dev-env/README.md`](../../../gitlab/awsds/dev-env/README.md) §*The releases*. A notebook
  that does not trust the root fails `git clone` with the opaque error INT-19 exists to prevent, so this
  build gated INT-09's clone (verification xi).

### 3. Make Identity Center the only sign-in, and read the edition answer (D20, Lesson 12)

SAML login is Free in CE; Group Sync, protected environments and deployment approvals are Premium, so the
persona groups' memberships are kept by hand and the CE gate is a `when: manual` job under `rules:` on a
protected tag. The SAML procedure is runbook §A, the namespace runbook §I step 7.

- **3.1** The custom SAML 2.0 application `GitLab` in the Identity Center console (the Identity account, the
  delegated administrator), every field named (Lesson 16): the ACS URL
  `https://gitlab.awsds.internal/users/auth/saml/callback`, the audience `https://gitlab.awsds.internal`,
  `Subject` (`emailAddress`) and `email` (`basic`) both mapped from `${user:email}`, the four persona groups
  assigned and `sso-group-infrastructure` left out, since GitLab's administrator is the local account (1.8).
- **3.2** The SAML block in `gitlab.rb.tftpl`, from `saml_idp_sso_target_url` and `saml_idp_cert_pem`,
  typed from the application's metadata into the gitignored `saml.auto.tfvars` (the project folder's
  `secrets/`, runbook §A) and applied 2026-10-12, the S3 object alone; the round-trip is verification iii.
  The Identity Center certificate runs to 2031-10-12. The portal is reachable from any network (D39) and
  GitLab only through the tunnel; a sign-in loop has two suspects, an untrusted certificate and the
  browser's policy on a `POST` from Identity Center's public origin to a private host, which no AWS
  instrument reads (Lesson 43).
- **3.3** The edition answer, read 2026-10-12 on CE v19.4.2 (verification iv): a project's CI/CD settings
  show neither protected environments nor deployment approval rules. Stage 8's two gates take the CE
  fallback, protected tags plus hand-maintained membership: the control is who can push the tag, and
  CloudTrail on the deploy roles (INT-08) is the record of what happened.
- **3.4** The shared namespace `awsds/` (group ID 4, private), created 2026-10-12 through the user's browser
  session: one group holding the repositories, shared by every persona rather than owned per environment, as
  D21's larger branch requires with one Interactive account.
- **3.5** The four persona groups inside it, private: `awsds/data-scientists` (ID 5),
  `awsds/deployment-managers` (6), `awsds/governance-managers` (7) and `awsds/dev-env-stewards` (8). They
  mirror the Identity Center groups in membership and deliberately not in name: a bare name is a GitLab
  object that grants nothing in AWS (the identity seam's first rule). Nothing enforces the pairing until a
  Premium upgrade automates it, so it is re-checked by hand when people change. The data-scientist persona
  joined its group on 2026-10-12 and the other three on 2026-10-24, by the user.
- **3.6** The repositories `awsds/app-etl` (ID 2) and `awsds/dev-env` (ID 3), private, created 2026-10-12.
  On `dev-env`, `data-scientists` is Developer and `dev-env-stewards` Maintainer, and the tag pattern `*-v*`
  is protected with creation for Maintainers only, so only the stewards push a release tag: Stage 8 step
  1.0's shape, taken here. `app-etl`'s roles are Stage 8's.

### 4. Publish docs on GitLab Pages (D36)

Pages serves user-supplied content, so it lives on a domain distinct from the GitLab host, or a published
page could read the GitLab session cookie. The zone `awsds-pages.internal` is associated with
`VPC-SharedServices` and `VPC-Networking` alone (6c pass 2): the tunnel and the runners resolve it, no
spoke's compute does.

- **4.1** The Pages block in `gitlab.rb.tftpl`: `pages_external_url "https://awsds-pages.internal"`, Pages'
  nginx vhost serving the wildcard leaf (`gitlab_pages['nginx']`, GitLab 19.2's layout, runbook §R), and
  `gitlab_pages['access_control'] = true`, so a page needs a GitLab session on top of the VPN. A wildcard
  domain behind the Omnibus nginx needs no secondary IP (that is for custom domains), and access control is
  a Free-tier feature.
- **4.2** Pages was proven 2026-10-12: `app-etl`'s `pages` job published `https://app-etl-ffa1fa.awsds-pages.internal`
  (a unique domain, GitLab's default), the runner read it back with `ssl_verify=0`, and the laptop rendered
  it after a one-time OAuth consent to GitLab's own Pages application (scope `api`; runbook §K). A notebook
  cannot resolve the Pages zone, by design, so its trust of the root is proved by INT-09's clone.

### 5. Finish the registries — `production/registry/` `[P]`, 5.b only (D14, INT-02)

Under design B the pull-through cache is how a public image reaches a private build without the proxy. The
slice was applied in two halves; everything in it is `[P]`, and free at rest but for its key (USD 1.00 a
month) and the stored bytes.

- **5.a** The first half was applied at 6a pass 0 on 2026-08-21, as `awsds-infra-prod`, because Stage 6
  step 5.0 pushed into it: the `base` and `dev-env` repositories (5.1), CodeArtifact (5.3), the slice's KMS key and the
  consumer-facing policies (5.4).
- **5.b** The second half was applied here: the pull-through cache (5.2) and the per-application repositories (5.1), with the
  consumer map re-cut (decision 7).
- **5.1** The repositories: `awsds-prod-ecr-base` and `awsds-prod-ecr-dev-env` (5.a), and
  `awsds-prod-ecr-app-etl` (5.b), one per application, each with tag immutability, basic scan-on-push and a
  lifecycle of two rules (untagged images expire after 14 days, the 30 newest tagged are kept). The
  application repository's pullers came with Stage 8 (`APP_REGISTRY_CONSUMERS`, Stage 8 step 2.4).
- **5.2** Three pull-through cache rules for credential-free upstreams, ECR Public, `registry.k8s.io` and
  Quay (`cache.tf`); Docker Hub needs an `ecr-pullthroughcache/…` secret, its documented prefix, and is added
  only when a build needs it. The traps:
  - Immutability must not reach the cache repositories: an immutable tag blocks the cache update, so no
    creation template sets it for the cache prefixes (`MUTABLE`, AES256), while the project's own
    repositories set it per repository. `SC-5` reads it.
  - The first pull *"may require a route to the internet"* (ECR's page), and this estate has none. Measured
    2026-10-12 at 6.4, it needed none: ECR fetched the upstreams itself (verification vii, `SUP-087`,
    decision 3). The fallbacks ranked for the other answer were (a) pull the public image through the proxy
    and push it into ECR, measured at 6c 5.8, (b) the first pull from `VPC-Networking`'s public tier, and
    (c) a NAT gateway in `VPC-SharedServices`, the first named candidate for D38's contingency.
  - The cache's repositories are created by ECR, so a consumer grant rides on the registry-level permission
    policy, never on a per-repository one.
  - A creation template carrying tags needs a creation role: without one, ECR creates the repository as
    `AWSServiceRoleForECRTemplate`, which is refused `ecr:TagResource`, and every first pull reads `not
    found` (`SUP-086`). The templates carry no tags since 2026-10-12.

  A pull imports every platform of a multi-architecture index (`SUP-087`). A build on the `open` plane can
  also pull a public image through the proxy, so the cache is for what a build should not fetch twice or
  should find scanned, not for reach.
- **5.3** CodeArtifact `awsds-prod-packages`, with `pypi` (`public:pypi`) and `crates`
  (`public:crates-io`), has no consumer (decision 6): every installer in the estate reads public PyPI
  through the proxy, and nothing in the repository mints the token a client needs. If it gets one: the
  service fetches from the external connection, so a client with no internet still resolves an uncached
  package; a repository carries one external connection, hence two repositories; and a client in a no-route
  VPC downloads `crates` assets from the AWS-owned `assets-<account>-<region>` bucket through the S3 gateway
  endpoint, which the `vpc` module's bucket families do not admit, while `pypi` needs no S3.
- **5.4** The consumer-facing policies: both repository policies, CodeArtifact's two and the key's grant are
  built from `REGISTRY_CONSUMERS` in `scripts/tfhygiene/backend.py`, so a vend adds one map entry
  (Lesson 14). The map names Sandbox alone since 2026-10-12 (decision 7). The slice's own key is
  option-preservation measure 3.
- **5.5** `egress/` and `registry/`'s 5.b were applied 2026-10-12 as `awsds-infra-prod`, both re-planned
  `No changes`. The cross-account pull proof is 6d's (INT-01); `./aws/supplychain.py` keeps the mechanical
  half readable.
- **5.6** The persona sets' ECR grants, scoped by repository: the scope the user took on 2026-10-22, as
  recommended, applied the same day by Claude on the user's authorization in `identity/sso/`, the promise
  carried at the receiving end (Lesson 34). `DataScientistAccess` pulls `awsds-prod-ecr-dev-env`
  (`PullTheHouseImage`), whose repository policy already admitted Sandbox, so the persona's grant was the
  missing half (Lesson 28); `DataScientistProdAccess` reads and pulls each application repository by name
  (`ReadAndPullTheApplicationImages`); `DevEnvStewardAccess` reads the metadata and scan findings of `base`
  and `dev-env`, no pull. `GetAuthorizationToken` and the registry-level reads stay on `*`. Each ARN is built
  from `production/registry/`'s names in `identity/sso/locals.tf` (`ecr_repository_arns`), never a pattern,
  so a new application's repository joins once it exists. A network drop during the apply left the slice's
  state and lock behind, recovered the same evening on the user's authorization (the log).

### 6. Stand up the build runner — `production/runners/` `[E]`, and retire the buildbox

A VPN-only GitLab serves no JWKS that IAM can fetch, so OIDC federation is unavailable and the instance
profile is the machine credential (principle 2); the runner is `[E]` because it holds nothing worth
keeping. It is the buildbox's successor, the same `amd64` shape in the same VPC behind the same proxy, but it
pushes with its instance profile rather than a person's token, so the control moves to who can run a job on
it (protected refs, project locks) and to the immutable tags. Its procedures are runbook §K.

- **6.1** `production/runners/`, applied 2026-10-12 through `make gitlab-up`: an `m8i.xlarge` (decision 5),
  Name tag **`awsds-prod-runner`**, `amd64` because the images are, a 64 GiB root. The user data trusts the
  root from 2.3's parameter and registers with an authentication token (`glrt-…`) read at boot from 1.1's
  `awsds-prod-runner-token`, never from a gitignored tfvars (Lesson 61) or a user-data literal; the runner is
  created first in GitLab, which hands the token back, and each session's instance registers as a new
  runner manager under it. The role pushes to the image repositories, pulls through the cache and reads its
  token and the CA root, with no deploy permission: the deploy runner and its roles are Stage 8's, kept apart
  so this role never accumulates them. The runner is a **protected project runner** of `awsds/app-etl`,
  linked to `awsds/dev-env` and locked, never an instance runner: any job reads the role through the
  metadata service (hop limit 2), and an instance runner serves every project, a self-registered account's
  included while sign-up is open (Lesson 67). Amazon's ECR credential helper, pinned by digest, is mounted
  into every job beside `ECR_REGISTRY`, since `moby/buildkit:rootless` runs as UID 1000 and cannot install a
  registry client.
- **6.2** Every layer of the runner is a proxy client, because none inherits it:
  1. the boot script, with its own `export` and `dnf` unproxied (1.5);
  2. the runner service, a systemd drop-in with `HTTP_PROXY`/`HTTPS_PROXY`/`NO_PROXY`;
  3. the docker daemon, a second drop-in; a docker client `proxies` block would inject the host's `noProxy`
     into every container, outranking an image's own `ENV`, which is why Stage 8's smoke test reads the
     image's environment from its configuration;
  4. the build container, `config.toml`'s `[[runners]] environment`, in both cases (`HTTP_PROXY` and
     `http_proxy`), since tools disagree on which they read;
  5. the build itself, BuildKit's `--build-arg http_proxy=…` for `FROM` and package steps.

  `NO_PROXY` is `production/egress`'s `no_proxy_all_groups`, read at apply time, since the runner is `[E]`
  and applied after `egress/`. GitLab documents its wildcards as suffixes only and CIDR notation as ignored,
  so `10.0.0.0/8` would match nothing, and the intranet names are listed as suffixes
  (`.awsds.internal`, `.awsds-pages.internal`) beside literal addresses.
- **6.3** Images are built with BuildKit rootless (`moby/buildkit:rootless` under `seccomp=unconfined`,
  verification viii), not Kaniko, archived in 2025-06, and never with privileged Docker-in-Docker. Public
  dependencies (Julia, R, Rust, `conda.anaconda.org`, which the compute plane refuses) come through the
  proxy on the `open` build plane, so a failing fetch is a failure of the upstream or the name, never a 403
  from a list.
- **6.4** The first pipeline, 2026-10-12 (runbook §K's three files on `app-etl`): the build pushed
  `awsds-prod-ecr-app-etl:v0.1.0-0817e161`, the retry of the same commit was refused by the immutable tag,
  each cache rule pulled through once (5.2), and the proxy pair's job half ran (INT-21).
- **6.5** The buildbox retired into the build runner on 2026-10-12, in the repository alone, since nothing of
  it was left in AWS: its ledger of six hand builds is
  [`gitlab/awsds/dev-env/README.md`](../../../gitlab/awsds/dev-env/README.md) §*The releases*,
  [`runbooks/buildbox.md`](../runbooks/buildbox.md) stays as a pointer for the logs, and the empty state
  object `production/buildbox/terraform.tfstate` stays in the versioned state bucket.

### 7. Settle mirroring, and read INT-13

- **7.1** No standing mirror (decision 4): GitLab hosts the application repositories, this repository stays
  on GitHub, and a per-repository push mirror (Free; pull mirroring is Premium) is added only if INT-09's
  fallback needs it. A mirror, if ever enabled, re-reads 1.3's `no_proxy`: a port in that list breaks DNS
  resolution for mirroring.
- **7.2** INT-13, read 2026-10-25 by the user: in Data Governance, which has no VPC (D22, D26), the
  console's *Create host* form for a `GitLab self-managed` host with *Use a VPC* offers no VPC (*"No
  results"*), so a CodeConnections host for the private instance has nowhere to attach (verification ix).
  The user declined the *No VPC* attempt and nothing was created; the accepted path is a manual
  `git remote add` and push from inside the project. A path the step's premise lacked exists, a host with a
  VPC configuration in Production whose connection is shared to Data Governance by RAM and enabled in
  SageMaker Unified Studio: INT-13's row carries it and its cost, and the user decided on 2026-10-26 not to
  build it now (option A, [issue #268](https://github.com/felipenoris/AWS-DataScience/issues/268)).

### 8. Prove the lifecycle and rehearse the restore (D11, conventions §5.1 rule 6)

A `[D]` choice is a cost judgement that rule 7 re-opens if the boot is slow, and a recovery path never
walked is a claim, so the rehearsal ran while the instance held throwaway content.

- **8.1** The cycle, 2026-10-26: `make gitlab-down` destroyed the runners and the endpoints and stopped
  GitLab, the hub untouched; `make gitlab-up RUNNERS=0` brought the sign-in page up 1 min 42 s after the
  start (verification vi), the address kept. A host started before its `ssm` endpoint hibernates its agent
  for twenty minutes (`SUP-073`), so `scripts/slices.py` applies `egress/` before it starts the host (1.6),
  and the first `make gitlab-up` in that order read the host `Online` 1 min 20 s after its start.
- **8.2** The restore rehearsal, 2026-10-26: a backup by hand, the destroy of `tooling/`, the re-apply with
  the SAML variable file, the first boot restoring `gitlab-secrets.json` and installing the pinned release,
  and the restore, 24 min 16 s from the destroy's start to the restored sign-in page (verification v), the
  API, the Pages site and a laptop clone reading the pre-backup content. Runbook §B holds the procedure and
  the backup's schedule: the bootstrap's `awsds-gitlab-backup.timer` writes one at 03:00 UTC while the host
  runs, and every backup expires 30 days after its upload, so a GitLab down for longer holds no current
  backup (`SC-13` reads a note) and the DLM snapshots, which no procedure restores, are the only other copy.
- **8.3** `./aws/supplychain.py` with every profile before the cycle and after the restore, 2026-10-26: 0
  checks failed both times, and the diff was the instance id, the `[E]` runners and the newest archive's
  name, so no state leaked into the wrong layer.
- **8.4** The instruments: `./aws/supplychain.py` gained **`SC-11`** (GitLab's bypass literal against
  `egress/`'s `no_proxy_all_groups`, the deployed `gitlab.rb`'s four `['env']` blocks naming
  `http://proxy.awsds.internal:3128`, and a running runner's user data) and **`SC-12`** (each cache rule
  has a cached repository, 5.2's first-pull reading made durable), and `SC-8` reads the published leaves'
  runway; first run 2026-10-12, `SC-11`'s deployed half since 2026-10-18, its runners' half read
  2026-10-26. Decision 10 added `SC-13` (the newest backup's release against `gitlab_ce_version`) and
  `scripts/check-gitlab-pins.py` (in `make check` and the commit gate: `gitlab_ce_version`'s major.minor
  against `gitlab_runner_version`'s), each proven against a negative control on 2026-10-16. `./aws/proxy.py`
  `PX-3` compares all five planes, the SharedServices one included.

---

## Deliverables

Each is written so its output differs between working and broken (Lesson 13). `./aws/supplychain.py` is
the mechanical half; the behavioural proofs are the stage's own (Lesson 20):

- **The clone pair**: `git clone` of `awsds/app-etl` succeeds from the laptop with the tunnel up and from a
  notebook in a Sandbox project, INT-09 over the Sandbox↔SharedServices peering (verification xi). The
  record (1.4), the security-group rule (1.2) and the root in the image (2.6) were this stage's half.
- **The pipeline**: a commit to `app-etl` runs on the private runner and pushes to `awsds-prod-ecr-app-etl`,
  and a second push of the same tag is refused (6.4).
- **The proxy pair** (INT-21): the same build fails with the proxy variables removed and succeeds with them,
  the access log naming the runner's requests (6.4). On the `open` plane the readable refusal is a private
  destination or a non-443 `CONNECT`, never an unlisted public host.
- **The TLS quadruple** (INT-19): GitLab and Pages validate against the internal CA on the laptop, a
  `dev-env` notebook (GitLab only: the notebook does not resolve Pages), the runner and GitLab itself
  (verification x).
- **The identity pair**: an Identity Center user signs in through SAML with no account created by hand
  (verification iii), and the local administrator still signs in locally.
- **The lifecycle and the restore**: 8.1's cycle and 8.2's rehearsal (verifications v, vi).
- **The recordings**: the edition answer (3.3), the cache's first pull (5.2) and INT-13 (7.2).

## Validation

1. `./aws/supplychain.py`: every `SC-*` passes, `SC-11`, `SC-12` and `SC-13` included, and two runs across
   8.1's cycle differ only in what is `[E]` (8.3, 2026-10-26).
2. `./aws/proxy.py`: `PX-1`..`PX-4` pass, `PX-3` covering the build plane. Passed 2026-10-26 with the proxy
   running (`./aws/proxy.py --on-host`, [`promotion.md`](../runbooks/promotion.md) §N.7.1), its offline
   half the same day.
3. `./aws/egress.py` §6 at a session's end reads zero burn, a forgotten build runner being this stage's
   likeliest leak at 0.2117 USD/h: 0.0000 USD/h on 2026-10-12 and again on 2026-10-26, after the first
   `make gitlab-up` in the new order.

## Decisions due while executing

1. **TLS termination: nginx on the instance, or an internal ALB** (steps 1-2). Taken 2026-10-12: nginx on
   the instance. With no public certificate there is nothing for an ALB to terminate (D15), Omnibus's nginx
   serves the internal leaves, the Pages wildcard included, and the primary private IP survives stop/start,
   so the records hold. The ALB stays the documented alternative if instance-side TLS proves awkward, and it
   would land in `production/egress/`.
2. **ECR scanning: basic or enhanced** (5.1). Taken by the user 2026-10-12, as recommended: basic
   scan-on-push, free, feeding `DescribeImageScanFindings`, the API Stage 8's gate reads. Enhanced scanning
   (Inspector, USD 0.09/image + 0.01/re-scan) is decided at Stage 11 step 4 against a real bill, and it is
   not eventual full coverage: Inspector's ECR languages are C#, Go, Java, JavaScript, PHP, Python, Ruby and
   Rust, and Julia and R are on no AWS service's list, so it can buy Rust, Python beyond the OS packages and
   continuous re-scanning, never the two ecosystems the `dev-env` image exists to deliver. 6a's two images
   scanned to identical counts (CRITICAL 30, HIGH 430, all inherited from the SageMaker Distribution). The
   Julia/R residual is accepted rather than deferred, the Dev Env Steward's review of a pinned text manifest
   its named control (`institutional-delta.md`). Since 2026-11-15 basic scanning fails every image this
   estate pushes (`SUP-437`), so the gate it feeds reads nothing (Stage 11 decision 9).
3. **The pull-through cache, after 5.2's reading**. Taken by the user 2026-10-12: the three credential-free
   rules stay, the first pull having needed no route (verification vii).
4. **The mirroring policy** (7.1). Taken by the user 2026-10-12, as recommended: no standing mirror. The
   copy the deploy jobs read is Stage 8's own decision 2, taken the same day: a dual-push from the laptop
   into `awsds/infrastructure` (runbook §M).
5. **Runner shape** (6.1). Taken 2026-10-12: one `[E]` `amd64` instance, the `m8i.xlarge` measured on the
   buildbox, whose build is CPU-bound, with the docker executor, rebuilt per session; the
   docker-autoscaler/fleeting path waits for a measured queue wait. **Amended by the user 2026-10-24**: the
   host rises only in a session that asks for it, `make gitlab-up BUILD=1` (`var.build_runner`), its load
   history having read it busy about 4% of the 30.91 h it ran; the shape stays.
6. **CodeArtifact** (5.3). Taken by the user 2026-10-12, as recommended: kept, idle and free at rest, with
   neither its endpoints nor the `assets` bucket family until a consumer exists. The first consumer is a
   build that must not reach public PyPI, and it arrives with a token mechanism, an index URL and the
   gateway family in one change. Retiring it would lose D14's package proxy and INT-02.
7. **Staging in the registry consumer map** (5.4). Taken by the user 2026-10-12: cut, applied with 5.b.
   Staging pulls application images through Stage 8's grant and has no use for the `dev-env` image or the
   package proxy; the map's Staging row had come from 6b's rename, not from an argument.
8. **How a change to `gitlab.rb` reaches the host** (1.3). Taken 2026-10-12, as recommended: the rendered
   file as an S3 object the bootstrap fetches, re-fetched with `gitlab-ctl reconfigure` through an SSM
   session by the host's `awsds-gitlab-refresh` (runbook §R), the user data held by `ignore_changes`. The
   alternative, `user_data_replace_on_change`, makes every configuration edit a replacement of the host that
   holds the repositories.
9. **The SharedServices endpoint set a GitLab session carries** (1.6). Opened 2026-10-12 by the user's
   reading of the first `make gitlab-down`: `production/egress/` was one flat list of 14 endpoints, the
   module's core eight (`sts`, `logs`, `kms`, `ecr.api`, `ecr.dkr`, `athena`, `glue`, `lakeformation`) plus
   `sagemaker.api`, `sagemaker.runtime`, the Session Manager trio and `secretsmanager`, created and
   destroyed whole by `gitlab-up`/`gitlab-down`. Taken by the user 2026-10-12, as recommended: the SageMaker
   pair left the extras (12 endpoints, 0.120 USD/h), and `tooling/`'s bypass literal was re-copied without
   its four names. Nothing in this VPC calls SageMaker: Production's jobs and Stage 10's workers use
   `production/workloads-egress/` (Stage 9 3.3a), and the deploy runner's model-registry calls are
   control-plane calls the proxy carries on the `open` plane, so a stage that wants them private declares
   `sagemaker.api` here. The core stayed whole then; Stage 12 decision due 7 later overrode it for this VPC,
   without `athena` and `lakeformation` (`production/egress/main.tf`).
10. **Which `gitlab-ce` release the host installs** (1.3, 8.2; Stage 8 decision 24). Taken by the user
    2026-10-16, as recommended: `gitlab_ce_version = "19.4.2"` in `production/tooling/variables.tf`,
    installed as `gitlab-ce-19.4.2-ce.0.amazon2023`, the form GitLab's upgrade page gives for Amazon Linux
    2023; a release the repository lacks stops the boot at dnf. The unpinned bootstrap installed
    packages.gitlab.com's newest, the `amazon/2023` index carried 19.5.0 from 2026-10-15, and GitLab restores
    a backup only into *"exactly the same version and type"* that created it, `gitlab-backup restore`
    stopping on `GitLab version mismatch`: an unpinned rebuild would stop a recovery at the restore. The pin
    binds a rebuild and never the running host, since the user data is held (decision 8), so an upgrade made
    in a shell leaves the variable behind with no diff, visible only in the next backup's name, which `SC-13`
    compares with it. The upgrade and an older backup's restore are runbook §P and §B; the release the host
    runs is read from the help page's `gon.revision` (runbook §V).

## Verifications to answer while executing

| # | Question and answer | Step |
|---|---|---|
| i | Does the primary private IPv4 survive stop/start, so the two records never need repointing? **Yes, 2026-10-12**: stopped 15:44 and started 15:59 UTC, the same address before and after, both records untouched | 1.4 |
| ii | Does the restore-or-generate flow round-trip `gitlab-secrets.json` through Secrets Manager on a fresh boot? **Yes on both halves**: generated and pushed at the first boot, 2026-10-12; restored at 8.2's rebuild, 2026-10-26, with `gitlab:doctor:secrets` decrypting every model of the restored database, 0 failures | 1.5 |
| iii | Does the SAML round-trip complete, and with which NameID format and attribute mapping, in which browser? **Yes, 2026-10-12**: a data-scientist persona signed in through the Identity Center button and GitLab created the account; NameID `emailAddress` from `Subject = ${user:email}` plus the `email` attribute (`basic`); Chrome on macOS, no loop | 3.2 |
| iv | Are protected environments and deployment approval rules absent on this CE instance? **Absent, 2026-10-12** (CE v19.4.2, a test project's CI/CD settings): Stage 8's gates take the protected-tag shape | 3.3 |
| v | Does backup → destroy → restore reproduce a working instance, and in how long? **Yes, 2026-10-26: 24 min 16 s** from the destroy's start to the restored sign-in page: the destroy 1 min 17 s, the re-apply 58 s, the first boot 8 min 07 s, the restore 58 s, reconfigure 14 s | 8.2 |
| vi | How long from a start of the stopped host to the first HTTPS answer? **1 min 42 s, 2026-10-26**: nginx answered `502` 14 s after the start and the sign-in page `200` at 1 min 42 s. A fresh install's first boot, 2026-10-12: 8 min 44 s to `gitlab Reconfigured!`, the package through the proxy and then 5 min 03 s of Chef | 8.1 |
| vii | Does the first pull through a cache rule succeed with no route to the internet? **Yes, 2026-10-12, on all three rules, no fallback**: ECR fetched the upstreams itself as `AWSServiceRoleForECRPullThroughCache`, once the creation templates stopped carrying tags (`SUP-086`, `SUP-087`) | 5.2 |
| viii | Does the runner register through the authentication-token flow on a fresh instance, and does BuildKit rootless build and push without privileged mode? **Yes on both, 2026-10-12**: registered at first boot in 1 min 42 s; `moby/buildkit:rootless` under `seccomp=unconfined` built and pushed `awsds-prod-ecr-app-etl:v0.1.0-0817e161`, its registry login from the mounted ECR credential helper | 6.1, 6.3 |
| ix | Can a CodeConnections host be created toward `gitlab.awsds.internal` from the no-VPC domain account (INT-13)? **No, 2026-10-25**: Data Governance's host form lists no VPC for a `GitLab self-managed` host (*"No results"*), a *No VPC* host would look for the name on the public internet, and the user declined that attempt | 7.2 |
| x | Do GitLab and `https://<project>.awsds-pages.internal` validate against the CA on every surface that resolves them (INT-19)? **Yes on every surface**: the laptop, 2026-10-12 (`openssl s_client`, `curl --cacert`, Chrome once the root was trusted, runbook §C); the runner and Pages, 2026-10-12 (the runner's clones, its `pages-readback` job `ssl_verify=0`); the image, 2026-10-12 (2.6's smoke test); the notebook, 2026-10-26 (`promotion.md` §N.3 step 4: curl `200 ssl_verify=0`, `git ls-remote` stopping at GitLab's authentication wall with no certificate error, both Pythons `200 200`, a cell `200`) | 2.5, 4.2 |
| xi | Does a Sandbox project clone and push over the SharedServices peering (INT-09)? **Yes, 2026-10-26** (`promotion.md` §N.3 step 5): from a space on the house image's version 10, `awsds/app-etl` cloned with the persona's token and a branch pushed and deleted; SharedServices' flow log held the space's address reaching GitLab's on 443, accepted, and the proxy log no request to GitLab. The space's `.gitconfig` names the CodeCommit credential helper for every host, so git prompts only once the command resets the list (`-c credential.helper=`, `SUP-226`) | deliverables |
| xii | Does `gitlab-ctl reconfigure` complete without reaching the ACME server once `letsencrypt['enable'] = false` is set? **Yes, 2026-10-12**: the second boot's reconfigure completed in 5 min 03 s with no `letsencrypt` or ACME line in the console | 1.3 |
| xiii | Does a change to `gitlab.rb` reach the running host through 1.3's path, with no replacement of the instance planned? **Yes on both halves, 2026-10-12**: adding `ci_catalog_bundles` planned `0 to add, 1 to change, 0 to destroy`, the S3 object alone, and the user's first `sudo awsds-gitlab-refresh` ended in `gitlab Reconfigured!` | 1.3 |
| xiv | Does `make gitlab-down` leave both hub hosts running, and does `make down ENV=production` refuse them by name? **Yes on both, 2026-10-12**: after the first `gitlab-down` both hub hosts read `running`, the burn 0.0156 USD/h; with `DRY=1`, which runs nothing, both are refused by name (refusal 6) and `awsds-prod-gitlab` is the only `[D]` host the target stops | 1.6, 8.1 |
| xv | Does a rebuild install `gitlab-ce-19.4.2-ce.0.amazon2023`, and does `gitlab-backup restore` take the 19.4.2 backup with no version mismatch? **Yes on both, 2026-10-26**: `rpm -q` read `gitlab-ce-19.4.2-ce.0.amazon2023.aarch64`, and the restore ran to `Restore task is done` | 8.2, decision 10 |

## Risks

- Losing `gitlab-secrets.json` loses every backup at once: GitLab excludes it from its backups, and a
  restore without it cannot decrypt the database. The control is 1.5's flow on 1.1's container, which
  survives the host.
- A template edit can replace the host that holds the repositories (Lesson 64): the AMI and the user data
  are held, and the configuration travels outside them (1.2, 1.3, decision 8).
- A GitLab session could stop the hub for everyone: refusal 6 and the GitLab targets are the controls (1.6,
  verification xiv).
- A proxy variable missing from one layer fails a build as if the network were down, and a name missing
  from `NO_PROXY` fails open on the `open` plane, through the proxy to a public endpoint: `SC-11` is the
  instrument (1.3, 6.2).
- The edition limit reaches a load-bearing control (Lesson 12): in CE the gate is who can push a protected
  tag, not who approves a release (3.3).
- A missed CA surface fails as an opaque TLS error, and the image alone carries several bundles: the one
  source (2.3) and the four surfaces (2.5) are the controls.
- The supply chain shares Production's blast radius (D14, accepted), and the account with the estate's
  internet-facing hosts: the compensations are Stage 8's scoped deploy roles and CloudTrail alarms, and a
  build runner role with no deploy permission (6.1).
- A forgotten build runner burns 0.2117 USD/h: `./aws/egress.py` §6 at a session's end is the instrument
  (Validation 3).
- SAML lockout: a broken mapping would lock every SAML user out, and the local administrator (1.8) is the
  way back in.

---

*Stage index: [stages/INDEX.md](INDEX.md) · Plan core: [GENERAL_PLAN.md](../../GENERAL_PLAN.md)*
