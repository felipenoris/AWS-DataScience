# Runbook — GitLab

| | |
|---|---|
| **Scope** | The GitLab host (`production/tooling/`, `[D]`), its anchors (`production/foundation/`), the internal CA that certifies it (`production/pki/`), the runners (`production/runners/`, `[E]`) and the acts a person performs on them. Built by [Stage 7](../stages/stage-07-gitlab-runners-ecr.md); the design is in the stage file and the slices' own comments, and this file repeats none of it |
| **Operator** | The **infrastructure user** through `awsds-infra-prod` (Production, `InfrastructureAccess`) for every AWS act; GitLab's local administrator (`felipenoris`, §I) or a SAML user for everything inside GitLab's UI |
| **Instruments** | `./aws/supplychain.py` (`SC-1`..`SC-13`), `./aws/proxy.py`, `./aws/egress.py` §6 at the session's end; `./scripts/check-gitlab-pins.py` offline, in `make check` |

## S. The pieces

| Piece | Where | Layer |
|---|---|---|
| the host `awsds-prod-gitlab`, a `t4g.large` | `VPC-SharedServices`, private tier, az1 | `[D]` `production/tooling/` |
| its data volume, 20 GiB at `/var/opt/gitlab`, and the daily DLM snapshot (03:30 UTC, 7 kept) | the same slice | `[D]` |
| `gitlab.awsds.internal` and `*.awsds-pages.internal`, both A records to the host's private address | the two `[P]` zones of `production/foundation/`, the records in `tooling/` | `[D]` |
| `config/gitlab.rb`, rendered from `tooling/gitlab.rb.tftpl` | `s3://awsds-prod-gitlab-objects/config/gitlab.rb` | `[D]` object in a `[P]` bucket |
| the object-storage bucket and the backup bucket, under `production/registry/`'s key `alias/awsds-prod-registry` since Stage 12 step 11.2 | `production/foundation/` | `[P]` |
| `awsds-prod-gitlab-secrets` (`gitlab-secrets.json`), `awsds-prod-runner-token` | `production/foundation/`, containers only | `[P]` |
| the root CA, the two leaves, their keys in `awsds-prod-tls-gitlab` / `awsds-prod-tls-pages`, the certificates in `/datascience/prod/pki/*-pem` and `s3://awsds-prod-gitlab-objects/pki/` | `production/pki/` | `[P]`, never destroyed |
| the build runner `awsds-prod-runner`, an `m8i.xlarge` | `VPC-SharedServices`, private tier, az1 | `[E]` `production/runners/`, on `make gitlab-up BUILD=1` alone |
| the deploy runner `awsds-prod-runner-deploy` and the test runner `awsds-prod-runner-test`, two `t3a.small` | the same | `[E]` `production/runners/`; their token containers in `production/foundation/` |
| the `secretsmanager` endpoint beside the slice's core, `sts`, `logs`, `kms`, `ecr.api`, `ecr.dkr` and `glue`, and the Session Manager trio; no SageMaker endpoint (Stage 7 decision 9) | `production/egress/` | `[E]` |

Everything reaches the internet through `proxy.awsds.internal:3128` and nothing else: there is no default route in the VPC (D38). Everything reaches AWS through the VPC's endpoints and the S3 gateway, which is what the bypass list says.

## U. The session: up and down

The hub is somebody else's dependency, so a GitLab session leaves it alone (Stage 7 step 1.6): `make gitlab-up` and `make gitlab-down` touch `tooling/`, `egress/` and `runners/` and nothing else. `make gitlab-up` refuses while the proxy is stopped, as every `make up` does; a stopped WireGuard host refuses nothing (D39), and `make gitlab-down` reads neither. `make up ENV=production` / `make down ENV=production` do the same for every Production `[E]` slice and never touch the hub pair either (refusal 6).

**Up**, in this order:

1. Sign in as the infrastructure user (Production, `InfrastructureAccess`; one login covers every `awsds-infra-*` profile):

   ```bash
   ./aws/login.py
   ```

2. The hub, unless `make status` already reads both hosts running:

   ```bash
   make hub-up
   ```

3. GitLab's slices, in the script's rank order: `VPC-SharedServices`' endpoints applied, the host started (its Session Manager agent registers through the `ssm` endpoint among them), and the runners the session's pipelines need applied, each registering at its first boot (§K). The flags choose the runners:

   | Command | Runners | Their USD/h | For a session that |
   |---|---|---|---|
   | `make gitlab-up RUNNERS=0` | none | 0 | runs no pipeline, or comes before the runners' tokens are in their containers (§K): a runner that cannot register bills until `make gitlab-down` |
   | `make gitlab-up` | the deploy and test runners | 0.0376 | runs branch, merge-request and `main` pipelines, whose jobs all carry the test runner's tag, `pages` among them |
   | `make gitlab-up BUILD=1` | the build runner too | 0.2493 | runs a tag pipeline or builds an image: an application's tag `v<semver>` (`awsds/app-etl`, `awsds/app-ml`, `awsds/app-genai`, `awsds/app-dbt`), an `awsds/dev-env` release `<flavour>-v<semver>`, `awsds/deploy-image`'s pipeline. Their untagged jobs (`build-image`, `build-images`, the scans, `store-bundle`, `release`, `staging-gate`, `production-gate`, `build-deploy-image`) run on the build runner alone, and wait as *stuck* without it |

   The default raises the deploy and test runners:

   ```bash
   make gitlab-up
   ```

   A session that needs the build runner passes the flag to every `make gitlab-up` it runs:

   ```bash
   make gitlab-up BUILD=1
   ```

   `RUNNERS=0` raises no runner:

   ```bash
   make gitlab-up RUNNERS=0
   ```

   **`BUILD=1` lasts one apply**, like `GROUPS`: an apply of `runners/` without it destroys the build
   runner, whether a later `make gitlab-up` or a `make up ENV=production`, which applies `runners/` with
   the account's other `[E]` slices. A Production sitting beside a GitLab session names its slices with
   `ONLY=` ([`promotion.md`](promotion.md) §P). `RUNNERS=0` leaves `runners/` unapplied, so the runners
   an earlier `make gitlab-up` raised keep running until `make gitlab-down`; beside `BUILD=1` it is
   refused. `make status` prices `runners/` at 0.0376 USD/h, and at 0.2493 `with aws_instance.runner`
   while the state holds the build runner.

   **Before a tag, read the build runner running.** On 2026-11-22 an apply of `runners/` without the flag, at
   02:41:40 UTC, terminated the build runner R1 had raised half an hour before, and release G's pipeline #138
   held `build-image` until `make gitlab-up BUILD=1` raised it again at 04:01:22 (Stage 19's log). The read
   prints the instance's id, or nothing when the runner is down:

   ```bash
   aws ec2 describe-instances --filters Name=tag:Name,Values=awsds-prod-runner Name=instance-state-name,Values=running --query 'Reservations[].Instances[].InstanceId' --output text --profile awsds-infra-prod --region us-west-2
   ```

   Run it from a checkout at `origin/main`. On 2026-10-12 a project folder four merges behind ignored
   `RUNNERS=0`, since its Makefile predates the flag and make takes an unknown variable in silence, and
   applied that checkout's `egress/` and runner; a checkout from before `BUILD` raises the build runner
   on every `make gitlab-up`.

4. The tunnel on the laptop ([client runbook](client-vpn-proxy-configuration.md) §1); `gitlab.awsds.internal` resolves through it and nowhere else.

5. `https://gitlab.awsds.internal` answers **1 min 42 s after the start** (2026-10-26: started 01:29:03 UTC, nginx `502` from 01:29:17, the sign-in page `200` at 01:30:45; a start reconfigures nothing); each runner raised appears on `awsds/app-etl`'s **Settings → CI/CD → Runners** at the end of its own first boot (§K). **A Session Manager shell on the started host** opens once the agent registers, through the `ssm` endpoint: `make gitlab-up` applies `egress/` before it starts the `[D]` host (`scripts/slices.py`, `tooling` ranked above `egress`), and `describe-instance-information` read the host `Online` 1 min 20 s after its start on 2026-10-26 (started 03:15:09 UTC, 39 s after the last endpoint; `Online` at 03:16:29). A host started before the endpoint resolves the public address, times out and hibernates (`SSM Agent entering hibernation due to error` on the serial console), and `start-session` answers `TargetNotConnected` until the hibernation's retry registers it twenty minutes later (01:31 to 01:51 on 2026-10-26, the host started first). A fresh host after a re-apply meets the endpoints and registers at once. On 2026-10-26 at 21:18 the order held and the first call still failed: the host started 41 s after the `ssm` endpoint's creation, resolved the name to the endpoint's address and timed out there (`dial tcp 10.30.4.117:443: i/o timeout`, 21:20:53); the agent retried with no hibernation and read `Online` 7 min 21 s after the start.

**Down**, in the reverse order:

1. The runners destroyed, GitLab stopped, then the endpoints destroyed: the up order walked backwards. The target takes no runner flag and destroys every runner the state holds:

   ```bash
   make gitlab-down
   ```

2. The tunnel down ([client runbook](client-vpn-proxy-configuration.md) §2), unless another session needs it.

3. The hub, unless another session is on it; then what is left to bill:

   ```bash
   make hub-down
   ```

   ```bash
   make status
   ```

Stopped, GitLab bills its two volumes and its snapshots; running, `make status` prices the host and the runners (step 3). The whole hour, volumes included, is [`docs/PRICING.md`](../../PRICING.md)'s GitLab session: 0.1747 USD/h with `RUNNERS=0`, 0.2189 by default, 0.4376 with `BUILD=1`. The endpoints are `production/egress/`'s whole set, 10 at 0.010 USD/h each since `athena` and `lakeformation` left on 2026-12-03, and none of SageMaker's since Stage 7 decision 9; `glue` stays, so a GitLab session carries it whether or not anything in the VPC calls it.

**The first boot** of a fresh instance took nine minutes to `gitlab Reconfigured!` on 2026-10-12 and fourteen to the end of cloud-init, and 8 min 07 s to the end of cloud-init on 2026-10-26 (the readiness probe answering at once): the Omnibus package through the proxy (1.07 GB from Google's storage behind `packages.gitlab.com`), `gitlab-ctl reconfigure` (5 min), the readiness probe over loopback. Its log is `/var/log/awsds-gitlab-boot.log` on the host, readable with no SSM endpoint through the serial console:

```bash
aws ec2 get-console-output --profile awsds-infra-prod --region us-west-2 --instance-id "$(aws ec2 describe-instances --profile awsds-infra-prod --region us-west-2 --filters Name=tag:Name,Values=awsds-prod-gitlab Name=instance-state-name,Values=running --query 'Reservations[0].Instances[0].InstanceId' --output text)" --latest --output text
```

**A shell** is Session Manager, from any network, as the infrastructure user; you land as `ssm-user` with passwordless `sudo`. The host is found by its Name tag, which works from any folder; `terraform output` answers only in a folder where `production/tooling/` was initialised, and elsewhere hands the command an empty target (2026-10-12):

```bash
aws ssm start-session --profile awsds-infra-prod --region us-west-2 --target "$(aws ec2 describe-instances --profile awsds-infra-prod --region us-west-2 --filters Name=tag:Name,Values=awsds-prod-gitlab Name=instance-state-name,Values=running --query 'Reservations[0].Instances[0].InstanceId' --output text)"
```

## P. The installation

There is no hand installation. A GitLab host is built by Terraform and configured by its own first boot; what a person touches is the applies, then §I. The order, for a host that does not exist yet:

1. **Prerequisites**, as the infrastructure user with the hub up (§U steps 1-2): `production/foundation/` applied (the two buckets, the key, the two secret containers), `production/pki/` applied (the root and the two leaves, published), `production/egress/` up (`./scripts/slices.py up --env production --only egress`). The bootstrap reaches S3 through the gateway, Secrets Manager and SSM through the endpoints and `packages.gitlab.com` through the proxy; without the endpoints it dies at its first `aws` call.

2. **The apply** ([terraform-changes.md](terraform-changes.md) Recipe A) in `terraform-live/production/tooling/`: `terraform init -backend-config=backend.hcl`, plan, apply. 17 resources on 2026-10-12: the two security groups, the role and its profile, the rendered `gitlab.rb` as the S3 object, the data volume (50 GiB then, 20 since 2026-11-10), the instance, the attachment, the two records, the DLM role and policy, the alarm. `slices.py up` does not build: for a `[D]` slice it starts an instance that exists and says so when none does.

3. **The first boot**, cloud-init running `user-data.sh.tftpl` as root, logged to the serial console and to `/var/log/awsds-gitlab-boot.log` (§U gives the console command):
   1. the proxy into `/etc/environment`: the explicit proxy and the generated `NO_PROXY`;
   2. the data volume: the one disk that is not the root, formatted XFS only when it carries no filesystem (a re-attached volume keeps its data), mounted at `/var/opt/gitlab` by UUID through `/etc/fstab`;
   3. `jq` from the AL2023 repositories (S3, no proxy);
   4. the GitLab package repository for Amazon Linux 2023 with its three keys and `proxy=` set per repository, then `dnf install gitlab-ce-<release>-ce.0.amazon2023`, the release `tooling/variables.tf` pins (`gitlab_ce_version`, Stage 7 decision 10), under `/etc/gitlab/skip-auto-reconfigure`, so the package installs without configuring; a release the repository lacks stops the boot here;
   5. the fetch: `gitlab.rb` from `s3://awsds-prod-gitlab-objects/config/gitlab.rb`; the root into `/etc/gitlab/trusted-certs/`; the two leaves from their SSM parameters into `/etc/gitlab/ssl/<host>.crt`, each followed by the root, which is the chain the host serves; the two keys from Secrets Manager into `/etc/gitlab/ssl/<host>.key` at mode 600; `update-ca-trust`;
   6. `gitlab-secrets.json`: restored from `awsds-prod-gitlab-secrets` when the container holds a value, otherwise left for the reconfigure to generate;
   7. `gitlab-ctl reconfigure`, the first and the long one: Chef converges every service, initialises PostgreSQL and runs the migrations (5 min 03 s on 2026-10-12). `gitlab.rb` orders the supervisor after `network-online.target`, since Omnibus's default `After=multi-user.target` waits for cloud-init, which is waiting for this step;
   8. the generated `gitlab-secrets.json` pushed into its container, when step 6 generated nothing to restore;
   9. `/usr/local/sbin/awsds-gitlab-refresh` (§R) and the daily backup timer (§B) installed;
   10. the readiness probe over loopback, then `=== awsds gitlab first boot done`.

   Nine minutes to `gitlab Reconfigured!` and fourteen to the end, measured 2026-10-12.

4. **Then §I**: the root trusted on the laptop, the initial password, the first sign-in, the first refresh, the instance settings, the namespace.

**A rebuild.** `terraform apply -replace=aws_instance.gitlab` replaces the host and keeps the data volume: the bootstrap finds a formatted volume and mounts it, restores `gitlab-secrets.json` from its container, and the repositories, the database and the local Pages deployments are where they were. Adding `-replace=aws_ebs_volume.data` discards them, which is what the recovery from the first boot's deadlock did while the host held nothing (the stage log), and what the restore rehearsal in §B follows with a restore from the backup bucket. Neither touches `pki/` or the anchors. Both install `gitlab_ce_version`, the release the host runs.

**An upgrade** follows GitLab's upgrade page and its upgrade path, with a backup before it and another after (§B), so the newest backup is the new release's. The bootstrap leaves `/etc/gitlab/skip-auto-reconfigure` on the host, so the new package does not reconfigure by itself. The same sitting moves `gitlab_ce_version` to the new release and `runners/variables.tf`'s `gitlab_runner_version` to the newest runner of its major.minor (§K). The plan reads `No changes`, since the user data is held: the commit is the record. `./scripts/check-gitlab-pins.py` fails `make check` while the two pins' major.minor differ, and `./aws/supplychain.py` `SC-13` fails while the newest backup's release differs from `gitlab_ce_version`.

## I. The initial setup, on a fresh host

Once per host: after the stage's first apply, and after a replacement or the restore rehearsal (§B). Done on 2026-10-12 for the host the stage built; the local administrator is **`felipenoris`** since that day, born `root` and renamed at the first sign-in, still local and still the break-glass.

1. **Wait for the bootstrap**, fourteen minutes from launch (§U's first boot): `=== awsds gitlab first boot done` in the console, or in the shell:

   ```bash
   sudo cloud-init status --wait
   ```

2. **Trust the root on the laptop** (§C's first surface). Without it every browser marks `https://gitlab.awsds.internal` "Not secure", and the SAML round-trip later (§A) stops at the same wall; the chain the host serves verifies against the published root and against nothing else (`Verify return code: 0 (ok)` with the root, `self signed certificate in certificate chain` with the system store, 2026-10-12):

   ```bash
   aws ssm get-parameter --profile awsds-infra-prod --region us-west-2 --name /datascience/prod/pki/ca-root-pem --query Parameter.Value --output text > "$HOME/awsds-root.crt"
   ```

   ```bash
   sudo security add-trusted-cert -d -r trustRoot -k /Library/Keychains/System.keychain "$HOME/awsds-root.crt"
   ```

   Then restart the browser. Safari and Chrome read the keychain; Firefox reads it with `security.enterprise_roots.enabled` set to `true` in `about:config`, or takes the file under **Settings → Privacy & Security → Certificates → View Certificates → Authorities → Import**. `git` and Python are §C's other two commands.

3. **Read the initial password** in the shell; the file self-deletes 24 hours after the boot:

   ```bash
   aws ssm start-session --profile awsds-infra-prod --region us-west-2 --target "$(aws ec2 describe-instances --profile awsds-infra-prod --region us-west-2 --filters Name=tag:Name,Values=awsds-prod-gitlab Name=instance-state-name,Values=running --query 'Reservations[0].Instances[0].InstanceId' --output text)"
   ```

   ```bash
   sudo cat /etc/gitlab/initial_root_password
   ```

4. **The first sign-in**: `https://gitlab.awsds.internal`, user `root`, that password, with the tunnel up. Set a new password (**User settings → Password**) and keep the account local: it is GitLab's own break-glass when SAML breaks (Stage 7 step 1.8), and step 3 creates no other local account. The username may change (**User settings → Account**); it did on 2026-10-12.

5. **Bring the configuration current.** An apply that changed the S3 object after the boot (the first one did: `ci_catalog_bundles`) reaches the host only through the refresh, in the same shell; it ends in `gitlab Reconfigured!`, and anything else is read before going on:

   ```bash
   sudo awsds-gitlab-refresh
   ```

6. **The instance settings**, once per database: a restore (§B) carries them, and a fresh host without one comes up with GitLab's defaults, every setting below on (Lesson 17). The user list holds a `GitLab Duo` bot the instance created by itself (read 2026-10-12, v19.4.2); it holds nothing and stays. Done 2026-10-26 (Stage 7's log), read back from `GET /api/v4/application/settings`:

   | Page | Setting | Value |
   |---|---|---|
   | **General → Visibility and access controls → Restricted visibility levels** | *Public* | checked (`restricted_visibility_levels` `["public"]`): nothing here is reachable off the VPN, and a public project would still be readable by anything on it |
   | **General → New user account restrictions** | *Allow new user accounts* | on, with admin approval required (`signup_enabled`, `require_admin_approval_after_user_signup`), the user's choice of 2026-10-12 kept on 2026-10-26; Identity Center is the sign-in (Stage 7 step 3) and the local administrator the one exception |
   | **CI/CD → Continuous Integration and Deployment** | *Default to Auto DevOps pipeline for all projects* | off (`auto_devops_enabled`): a project without a `.gitlab-ci.yml` would run a pipeline nobody wrote once a runner exists |
   | **CI/CD → Runners → Runner version management** | *Fetch GitLab Runner release version data from GitLab.com* | off (`update_runner_versions_enabled`): the runner's release is pinned (Stage 8 decision 24), and the fetch was the host's only call to `gitlab.com` |
   | **Metrics and profiling → Usage statistics** | *Enable version check*, *Enable Service Ping*, *Enable Service Ping Generation*, *Enable Registration Features* | all off (`version_check_enabled`, `usage_ping_enabled`, `usage_ping_generation_enabled`, `usage_ping_features_enabled`): the daily version check and the weekly Service Ping went to `version.gitlab.com`; the release is pinned (Stage 7 decision 10) and read on the laptop (`upstream-releases.md`) |
   | **Metrics and profiling → Event tracking** | *Enable event tracking* (*Send event data to GitLab*), *Enable Snowplow tracking* | both off (`gitlab_product_usage_data_enabled`, `snowplow_enabled`): the product usage events, 9,240 `CONNECT`s and 38.5 MB sent to `events.gitlab.net` through the proxy between 2026-10-12 and 2026-10-26, the host's largest outbound by count, metadata leaving through the `open` build plane. The user's decision of 2026-10-26, no `TM` row |

   What the host still calls through the proxy: `packages.gitlab.com` and its Google storage redirect, at a package install or a dnf metadata refresh (§P). A release may add a channel: after an upgrade the two pages are read again, and `/awsds/prod/proxy` filtered on the host's address is the measurement.

7. **The namespace, the groups and the repositories** (Stage 7 steps 3.4-3.6): the group `awsds/`; inside it the four persona groups `data-scientists`, `deployment-managers`, `governance-managers` and `dev-env-stewards`, whose membership mirrors the Identity Center groups by hand and whose names are deliberately bare; the repositories `awsds/app-etl` and `awsds/dev-env`, created empty and private. On `dev-env`, **Manage → Members → Invite a group**: `awsds/data-scientists` as Developer and `awsds/dev-env-stewards` as Maintainer; **Settings → Repository → Protected tags → Add tag**: the wildcard `*-v*` (the image tag convention `<flavour>-v<semver>`; `v*` would match nothing this repository tags), allowed to create **Maintainers**, which in CE is the whole of the release gate. Done 2026-10-12.

8. **Then the runners** (§K), **SAML** (§A), and **Pages**, which the first pipeline proves (Stage 7 step 4.2).

## R. A configuration change

`gitlab.rb` is code (Stage 7 decision 8). A change is:

1. Edit `terraform-live/production/tooling/gitlab.rb.tftpl`, or a variable it reads.
2. Plan and apply `production/tooling/` by hand ([terraform-changes.md](terraform-changes.md) Recipe A). The plan shows the rendered file as the S3 object's diff and **no change to the instance**: `user_data` and `ami` are held, and a plan proposing a replacement is the signal to stop and read.
3. On the host, fetch and reconfigure:

   ```bash
   sudo awsds-gitlab-refresh
   ```

   The helper re-fetches `gitlab.rb`, the three certificates and the two keys, and runs `gitlab-ctl reconfigure`. Every reconfigure skips Let's Encrypt, since the template says `letsencrypt['enable'] = false`. A read in the first minutes after the helper can fail: on 2026-11-10, 44 s after the reconfigure's end, the sign-in page and a Pages site both answered `502`, and by 3 min 28 s after it they answered `200` and `302`.

The host's state is not in the user data, so a stop/start changes nothing and a rebooted host serves its last configuration.

**The NGINX keys** follow GitLab 19.2's layout ([`docs/REFERENCES.md`](../../REFERENCES.md)). The GitLab vhost's settings sit under `gitlab_rails['nginx']`, the Pages vhost's under `gitlab_pages['nginx']`, and the daemon's own settings under `nginx[...]`. An `nginx[...]` setting never reaches a service's vhost. A reconfigure line ending in `has been deprecated. Please use ... instead.` names a key still in the old layout; 19.4.2 printed three on 2026-11-10, and the refresh on the template's new keys printed none the same night. Which certificate each vhost serves reads on the host, one file per vhost under `service_conf/`:

```bash
sudo grep -rH 'ssl_certificate' /var/opt/gitlab/nginx/conf/
```

On 2026-11-10 `gitlab-rails.conf` named `gitlab.awsds.internal.crt` and its key, and `gitlab-pages.conf` `awsds-pages.internal.crt` and its key.

## C. The certificates

The leaves live 375 days and Terraform proposes their replacement inside the last 30 (`production/pki/`, `early_renewal_hours`). `./aws/supplychain.py` `SC-8` reads the runway from the published parameters and warns under 45 days. A re-issue is:

1. `terraform plan` on `production/pki/`: the two `tls_locally_signed_cert`, their parameters, objects and secret versions change; the root does not.
2. Apply, then §R step 3 on the host, which installs the new pair.
3. Record the date in the stage log.

**The root** lives ten years and its rotation is a rebuild of every client surface (D36 §6, rehearsed at Stage 12): the laptop, the `dev-env` image, the runners and GitLab itself. Its fingerprint is in the stage log; the one check that the root a client trusts is the one this slice generated is:

```bash
aws ssm get-parameter --profile awsds-infra-prod --region us-west-2 --name /datascience/prod/pki/ca-root-pem --query Parameter.Value --output text | openssl x509 -noout -fingerprint -sha256
```

**Trusting the root on a laptop** (step 2.5, INT-19's first surface; §I step 2 is the occasion). A browser's "Not secure" on `gitlab.awsds.internal`, `https` struck through, means the root is in no store the browser reads; the host's chain is not the suspect while step 4 passes with `--cacert`. Done on 2026-10-12 on the user's macOS laptop: Chrome stopped warning after steps 1-2.

1. Fetch the root from its one source (the same bytes are tracked as `gitlab/awsds/dev-env/base/ca-certificates/awsds-root.crt`; the fingerprint command above is the check that the two agree):

   ```bash
   aws ssm get-parameter --profile awsds-infra-prod --region us-west-2 --name /datascience/prod/pki/ca-root-pem --query Parameter.Value --output text > "$HOME/awsds-root.crt"
   ```

2. Put it in the store the browser reads, then quit and reopen the browser. macOS, the System keychain (Safari, Chrome, `curl`):

   ```bash
   sudo security add-trusted-cert -d -r trustRoot -k /Library/Keychains/System.keychain "$HOME/awsds-root.crt"
   ```

   Firefox reads the keychain once `security.enterprise_roots.enabled` is `true` in `about:config`, or takes the file under **Settings → Privacy & Security → Certificates → View Certificates → Authorities → Import**. Windows, an administrator prompt (Edge and Chrome read the store): `certutil -addstore -f Root awsds-root.crt`. Debian and Ubuntu: the file copied to `/usr/local/share/ca-certificates/awsds-root.crt`, then `sudo update-ca-certificates`; Fedora and Amazon Linux: copied to `/etc/pki/ca-trust/source/anchors/`, then `sudo update-ca-trust`, which is what the runner's bootstrap does.

3. `git`, which reads its own bundle and not the keychain:

   ```bash
   git config --global http.https://gitlab.awsds.internal/.sslCAInfo "$HOME/awsds-root.crt"
   ```

4. Verify, with the tunnel up. The keychain holds one copy, and `curl` with the system store reads `200` and `ssl_verify=0` (before step 2 it reads `self signed certificate in certificate chain`):

   ```bash
   security find-certificate -c "awsds internal root CA" /Library/Keychains/System.keychain
   ```

   ```bash
   curl -sS -o /dev/null -w 'http=%{http_code} ssl_verify=%{ssl_verify_result}\n' https://gitlab.awsds.internal/users/sign_in
   ```

Python's `requests` and `botocore` read `certifi`, not the keychain; for a session that must reach GitLab from Python on the laptop, `REQUESTS_CA_BUNDLE` pointing at a bundle that holds the root plus `certifi`'s, or `verify=` in the call. The `dev-env` image takes the root at build time (step 2.6); each runner at boot (step 6.1); GitLab itself in `/etc/gitlab/trusted-certs/` (step 1.3).

## B. Backup and restore

**The daily backup.** `awsds-gitlab-backup.timer` runs `gitlab-backup create CRON=1 STRATEGY=copy` at 03:00 UTC while the host is up and uploads the archive to `awsds-prod-gitlab-backup` (`backup_upload_connection` in `gitlab.rb`, the host's role, the bucket's key); a host down at 03:00 writes none, and every object expires 30 days after its upload (`aws s3api head-object` reports the date in its `Expiration` header: 2026-11-26 for the archive of 2026-10-26). The archive holds the database, the repositories and the local Pages deployments. `gitlab-secrets.json` is **not** in it, by GitLab's design: it lives in `awsds-prod-gitlab-secrets`, pushed by the first boot and restored by every later first boot before the first reconfigure (§P, step 1.5); the object-storage bucket is outside it too and survives the host. The data volume is snapshotted daily by DLM besides, host stopped or not, and no procedure here restores from a snapshot.

**A backup by hand**, before anything that can lose the host (the rehearsal, a rebuild, an upgrade): a Session Manager shell on the host (§U) and

```bash
sudo gitlab-backup create STRATEGY=copy
```

The command ends with the archive's name, `Uploading backup archive to remote storage awsds-prod-gitlab-backup ... done` and `Backup is done.` (15 MB on 2026-10-26, under two minutes). After `make gitlab-up` the shell opens once the agent registers through the `ssm` endpoint, which the target applies before it starts the host (§U step 5); a host started before the endpoint hibernates and answers `TargetNotConnected` for twenty minutes (01:31 to 01:51 UTC on 2026-10-26, the host started first). The gate before a destroy is the object read in the bucket, name, size and time:

```bash
aws s3api list-objects-v2 --profile awsds-infra-prod --region us-west-2 --bucket awsds-prod-gitlab-backup --query 'sort_by(Contents,&LastModified)[].{Key:Key,Size:Size,LastModified:LastModified}' --output table
```

**The release.** The name carries it before `_gitlab_backup.tar` (`1792979588_2026_10_26_19.4.2_gitlab_backup.tar`), and GitLab restores an archive only into the release that made it, `gitlab-backup restore` stopping on `GitLab version mismatch` otherwise; the re-apply installs `gitlab_ce_version` (§P, Stage 7 decision 10), so the two are compared before the destroy, which `./aws/supplychain.py` `SC-13` does for the newest archive. A backup older than the last upgrade is restored by a re-apply with `-var gitlab_ce_version=<the backup's release>`, then upgraded again along §P.

**The restore rehearsal** (Stage 7 step 8.2) is the backup above, `terraform destroy` of `production/tooling/` by hand (`scripts/slices.py` never destroys a `[D]` slice; `pki/` refuses a destroy outright), the re-apply, the first boot and the restore below. The runners are destroyed first (`make gitlab-down`: their security group is this slice's), and `production/egress/` stays up (the first boot reads SSM and Secrets Manager through the endpoints). Both plans take `-var-file=<project folder>/secrets/saml.auto.tfvars`, or the host comes up without its SAML block; from an initialised slice folder ([`terraform-changes.md`](terraform-changes.md) Recipe A):

```bash
AWS_PROFILE=awsds-infra-prod terraform -chdir=terraform-live/production/tooling plan -destroy -input=false -var-file=<project folder>/secrets/saml.auto.tfvars -out="$HOME/tmp/tooling-destroy.tfplan"
```

```bash
AWS_PROFILE=awsds-infra-prod terraform -chdir=terraform-live/production/tooling apply -input=false "$HOME/tmp/tooling-destroy.tfplan"
```

```bash
AWS_PROFILE=awsds-infra-prod terraform -chdir=terraform-live/production/tooling plan -input=false -var-file=<project folder>/secrets/saml.auto.tfvars -out="$HOME/tmp/tooling-apply.tfplan"
```

```bash
AWS_PROFILE=awsds-infra-prod terraform -chdir=terraform-live/production/tooling apply -input=false "$HOME/tmp/tooling-apply.tfplan"
```

The destroy lists 17 resources (2026-10-26): the instance, the data volume with its attachment and DLM policy, the two records, the `gitlab.rb` object, the host's role and profile, the two security groups, the status-check alarm. The secrets' resource policies name the host's role as a string in `aws:PrincipalArn`, so the re-created role keeps its reads. The first boot (§U) ends in `=== awsds gitlab first boot done`, with `restored from Secrets Manager` and the `rpm -q gitlab-ce` line of the pinned release in `/var/log/awsds-gitlab-boot.log`, readable from the serial console before the agent is up.

**The restore**, in a Session Manager shell on the new host:

1. The archive, fetched as `git`'s (the host's role reads the bucket and decrypts under its key):

   ```bash
   sudo aws s3 cp "s3://awsds-prod-gitlab-backup/<archive>" /var/opt/gitlab/backups/ --region us-west-2 && sudo chown git:git "/var/opt/gitlab/backups/<archive>"
   ```

2. The processes that write the database stopped:

   ```bash
   sudo gitlab-ctl stop puma && sudo gitlab-ctl stop sidekiq
   ```

3. The restore, `BACKUP` being the name before `_gitlab_backup.tar`. It asks twice, before wiping the database and before rebuilding `authorized_keys`; `force=yes` answers both (19.4.2's `lib/backup/targets/database.rb` and `lib/tasks/gitlab/shell.rake`), and SSM Run Command, which has no terminal, needs it (2026-12-04):

   ```bash
   sudo gitlab-backup restore BACKUP=<timestamp>_<date>_<release> force=yes
   ```

4. Reconfigure and restart, then check. Run straight after the restart, `gitlab:check` reads GitLab Shell's internal API unreachable and Sidekiq not running while both boot (2026-10-26 and 2026-11-10); a minute later both read `OK`:

   ```bash
   sudo gitlab-ctl reconfigure && sudo gitlab-ctl restart
   ```

   ```bash
   sudo gitlab-rake gitlab:check SANITIZE=true
   ```

5. The secrets file against the database it decrypts (a mismatch leaves every encrypted column unreadable, the CI/CD variables and the runner tokens among them):

   ```bash
   sudo gitlab-rake gitlab:doctor:secrets
   ```

A restore proves itself by a pre-backup repository cloning cleanly and the API reading what it read before the backup: the projects, `main`'s commit and the tags, the users and groups, the runners (their records survive and read `online` on their restored `contacted_at` until the timeout; the hosts re-register at the next `make gitlab-up`), and the instance settings, which travel with the database (§I step 6), while a fresh host without a restore carries GitLab's defaults. **Measured 2026-10-26** (Stage 7 step 8.2, the log): the destroy 1 min 17 s, the re-apply 58 s, the first boot 8 min 07 s, the fetch and the restore of a 15 MB archive 58 s (six `ERROR: must be owner of extension` lines, GitLab's documented noise for a restore run as the `gitlab` database user; `unable to reset refs ... Proceeding with a normal restore` per repository on the empty Gitaly), `reconfigure` 14 s, the sign-in page back 24 min 16 s after the destroy began. The object-storage families (`uploads`, `artifacts`, `pages`, `lfs`, `packages`, ...) each restore in a second: they live in the bucket. A browser session outlives the restore through its remember-me cookie; Redis is not in the archive, so a plain session signs in again.

**A smaller data volume** is the rehearsal with the new `data_volume_size` committed before the re-apply ([Stage 12](../stages/stage-12-observability-finops.md) step 5.3). EBS never shrinks a volume ([`docs/REFERENCES.md`](../../REFERENCES.md)), and the plan does not say so: a smaller value reads `aws_ebs_volume.data will be updated in-place` (provider 6.68.0, 2026-11-09), a change EBS does not make. **Done 2026-11-10** (Stage 12's log): the destroy 1 min 28 s, the re-apply 58 s, the first boot 9 min 06 s from the launch with `mounted: /dev/nvme1n1 xfs 19.9G`, the restore of a 14 MB archive done 20 min 23 s after the destroy began; `df` read 925M used of 20G after it and 1.1G of 50G before. A larger value is the in-place update EBS accepts, then the filesystem grown in a shell on the host, the volume holding XFS on the whole device:

```bash
sudo xfs_growfs -d /var/opt/gitlab
```

**A new key under the data volume** is the same rehearsal with `aws_ebs_volume.data`'s `kms_key_id` committed before the re-apply. **Done 2026-12-04** (Stage 12 step 11.2.2, its log), onto the registry key, every step through SSM Run Command: the destroy 1 min 05 s, the re-apply 58 s, the first boot 8 min 40 s after it, the restore of a 25 MB archive 1 min 21 s, the sign-in page back 15 min 15 s after the destroy began.

## K. The runners

Each runner is a project runner, never an instance runner (step 6.1), and an `[E]` host of `production/runners/` that registers at its first boot from its token container. Which `make gitlab-up` raises which runner is §U step 3.

| Runner | Host | Takes | Projects | Raised by |
|---|---|---|---|---|
| the build runner `awsds-prod-runner` | `m8i.xlarge` | untagged jobs, on protected refs alone | `awsds/app-etl`, `awsds/dev-env`, and `awsds/deploy-image`, assigned in the admin area; `awsds/app-ml`, `awsds/app-genai` and `awsds/app-dbt`, linked 2026-11-22 | `make gitlab-up BUILD=1` |
| the deploy runner `awsds-prod-runner-deploy` | `t3a.small` | jobs tagged `awsds-deploy`, on protected refs alone | `awsds/app-etl`, `awsds/dev-env`; `awsds/app-ml`, `awsds/app-genai` and `awsds/app-dbt`, linked 2026-11-22 | `make gitlab-up`, with or without `BUILD=1`, once `deploy_image_digest` is set |
| the test runner `awsds-prod-runner-test` | `t3a.small` | jobs tagged `awsds-test`, on any ref | `awsds/app-etl`, `awsds/dev-env`, `awsds/ci-gates`; `awsds/app-ml`, `awsds/app-genai` and `awsds/app-dbt`, linked 2026-11-22 | `make gitlab-up`, with or without `BUILD=1` |

### The build runner

The build runner is a **protected project runner** of `awsds/app-etl` (step 6.1). Any job on the host reads the instance role's credentials through the metadata service, and the role pushes to every image repository of `production/registry/`. An instance runner serves every project on the instance, including a self-registered account's while sign-up is open; a protected project runner serves only the protected branches and tags of the projects it is enabled in, so whoever can push an image is whoever can push a protected ref there.

1. **Create it in GitLab**, as the local administrator: `awsds/app-etl` → **Settings → CI/CD → Runners → Create project runner**: no tags, **Run untagged jobs** checked, description `awsds-prod-runner`, **Protected** checked. GitLab shows the authentication token (`glrt-…`) once.

2. **Put the token into its container**, once, by hand, as the infrastructure user; it never enters a file in this repository. The command waits for a paste and echoes nothing:

   ```bash
   aws secretsmanager put-secret-value --profile awsds-infra-prod --region us-west-2 --secret-id awsds-prod-runner-token --secret-string "$(read -rs T && printf '%s' "$T")"
   ```

3. **Link it to `dev-env`**: `awsds/dev-env` → **Settings → CI/CD → Runners → Other available project runners → Link** (GitLab 19.4's label for what older versions call Enable), then on the runner's edit page **Lock to current projects**, so no third project links it. Done 2026-10-12 for step 2.6, whose pipeline `dev-env` carries ([`gitlab/awsds/dev-env/README.md`](../../../gitlab/awsds/dev-env/README.md)). `awsds/deploy-image` was assigned the runner in the admin area, the runner staying locked ([`gitlab/awsds/deploy-image/README.md`](../../../gitlab/awsds/deploy-image/README.md)).

A `make gitlab-up BUILD=1` that finds no build runner then boots a new instance that retries its first AWS call, the CA root's read, for up to five minutes while its role's credentials propagate, installs the `gitlab-runner` release `runners/variables.tf` pins, waits up to ten minutes for GitLab's sign-in page, reads the token and registers as a new runner manager under the same runner. The pin follows the server's major.minor, `tooling/variables.tf`'s `gitlab_ce_version` (Stage 8 decision 24, Stage 7 decision 10), so a GitLab upgrade moves both in the same sitting (§P). The instance's AMI is the public parameter's value when it is created, held for its life (Stage 8 decision 25), so an Amazon Linux release replaces no running runner. `make gitlab-down` destroys it, and so does any apply of the slice without the flag (§U step 3); GitLab removes a manager that stops contacting it. The runner's first-boot log is `/var/log/awsds-runner-boot.log`, readable through the serial console like GitLab's (§U); `gitlab-runner verify` and `/etc/gitlab-runner/config.toml` are on the host, reachable like §U's shell.

**What a job can rely on**:

- the proxy in both cases, `HTTP_PROXY`/`http_proxy`, `HTTPS_PROXY`/`https_proxy` and `NO_PROXY`/`no_proxy`; a build that pulls or installs anything passes them on as build arguments;
- the CA root at `/etc/gitlab-runner/certs/ca.crt` (the helper installs it for the clone; a script copies it into its own store);
- `ECR_REGISTRY`, this account's registry host;
- `/usr/local/bin/docker-credential-ecr-login`, mounted read-only from the host: Amazon's ECR credential helper, pinned by digest in `runners/variables.tf`. A job writes `{"credHelpers":{"<ECR_REGISTRY>":"ecr-login"}}` into `~/.docker/config.json`, and every pull and push on that registry signs in as the instance role, whose credentials the helper reads from the metadata service two hops away. The build image, `moby/buildkit:rootless`, runs as UID 1000 and cannot install a client of its own.

**The first pipeline** (step 6.4) is three files on `app-etl`'s `main`, and Stage 8 step 2.2 replaces them with the application template, [`examples/app-etl/`](../../../examples/app-etl/README.md), whose pipeline includes §G's gates (the procedure: "The application template" below); what follows is the first pipeline's record. It answers verification viii (registration, and BuildKit rootless building and pushing without privileged mode), verification vii (the cache's first pull with no route, on all three upstreams, which turns `SC-12` green), the pipeline deliverable (the push, then the immutable tag) and INT-21's proxy pair. Stage 8 owns the pipeline types; this is the shape that proves the runner.

`Dockerfile`, the image: its base comes through the cache, its `RUN` through the proxy:

```dockerfile
ARG REGISTRY
FROM ${REGISTRY}/ecr-public/docker/library/alpine:3.22
RUN apk add --no-cache ca-certificates
```

`ci/cache-probe.Dockerfile`, one image from each cache rule; it is built and discarded:

```dockerfile
ARG REGISTRY
FROM ${REGISTRY}/k8s/pause:3.10 AS k8s
FROM ${REGISTRY}/quay/prometheus/busybox:latest AS quay
FROM ${REGISTRY}/ecr-public/docker/library/busybox:1.37 AS ecr
FROM scratch
COPY --from=k8s /pause /probe/k8s-pause
COPY --from=quay /bin/busybox /probe/quay-busybox
COPY --from=ecr /bin/busybox /probe/ecr-busybox
```

`.gitlab-ci.yml`:

```yaml
stages: [build]

variables:
  IMAGE_REPO: awsds-prod-ecr-app-etl
  BUILDKITD_FLAGS: --oci-worker-no-process-sandbox

.buildkit:
  image:
    name: moby/buildkit:rootless
    entrypoint: [""]
  before_script:
    - mkdir -p ~/.docker
    - printf '{"credHelpers":{"%s":"ecr-login"}}' "$ECR_REGISTRY" > ~/.docker/config.json

build-image:
  extends: .buildkit
  stage: build
  script:
    - >
      buildctl-daemonless.sh build --frontend dockerfile.v0 --local context=. --local dockerfile=.
      --opt build-arg:REGISTRY="$ECR_REGISTRY"
      --opt build-arg:http_proxy="$http_proxy" --opt build-arg:https_proxy="$https_proxy" --opt build-arg:no_proxy="$no_proxy"
      --output type=image,name="$ECR_REGISTRY/$IMAGE_REPO:v0.1.0-$CI_COMMIT_SHORT_SHA",push=true
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH

cache-probe:
  extends: .buildkit
  stage: build
  script:
    - >
      buildctl-daemonless.sh build --frontend dockerfile.v0 --local context=. --local dockerfile=ci
      --opt filename=cache-probe.Dockerfile --opt build-arg:REGISTRY="$ECR_REGISTRY"
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
      changes: [ci/cache-probe.Dockerfile]

proxy-pair:
  stage: build
  image: public.ecr.aws/amazonlinux/amazonlinux:2023
  script:
    - curl -sS -o /dev/null -w 'through the proxy -> %{http_code}\n' --max-time 20 https://pypi.org/
    - >
      if env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY curl -sS -o /dev/null --max-time 20 https://pypi.org/;
      then echo "FAIL: the internet answered with no proxy, so a route exists"; exit 1;
      else echo "no proxy, no answer: the proxy is the only way out"; fi
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
      when: manual
```

The readings, in order:

1. `build-image` and `cache-probe` run on the push; the protected runner takes the first push's pipeline, since `main` is protected before that pipeline exists. `moby/buildkit:rootless` and the job images come from Docker Hub and ECR Public through the proxy (the plane is `open`); every `FROM` is a pull through a cache rule, which ECR answers by creating `<prefix>/<upstream path>` from the rule's creation template and importing every platform of the upstream index; the push leaves by the `ecr.api`/`ecr.dkr` endpoints and the layers by the S3 gateway, since the job carries the host's `NO_PROXY`. A `FROM` that reads `not found` while the runner's `GetAuthorizationToken` succeeds is ECR failing to create the cache's repository: CloudTrail names the refusal under `AWSServiceRoleForECRTemplate`, and a creation template that carries tags or a KMS key needs a creation role (`registry/cache.tf`).
2. **Retry** `build-image`: the same commit builds the same tag, and ECR refuses the push: *"The image tag '…' already exists in the 'awsds-prod-ecr-app-etl' repository and cannot be overwritten because the tag is immutable."* That refusal is the deliverable's second half.
3. Run `proxy-pair` by hand: `through the proxy -> 200`, then `curl: (28) Connection timed out` and `no proxy, no answer`.

Measured 2026-10-12 (the stage log): `build-image` in about 8 s, the cache's first pull 1.3 s with the import, and all three readings as written here.

**Pages** (step 4.2): a job carrying `pages: true` publishes its `public/` directory; GitLab adds `pages:deploy`, and the site lives at `$CI_PAGES_URL`, a unique domain under the wildcard (`https://app-etl-ffa1fa.awsds-pages.internal` for `app-etl`, shown under **Deploy → Pages**). The jobs added to the first pipeline, with `stages: [build, verify]`:

```yaml
pages:
  stage: build
  image: public.ecr.aws/docker/library/alpine:3.22
  script:
    - mkdir -p public
    - >
      printf '<!doctype html><title>app-etl</title><h1>app-etl</h1><p>Published by job %s on %s from commit %s.</p>\n'
      "$CI_JOB_ID" "$CI_RUNNER_DESCRIPTION" "$CI_COMMIT_SHORT_SHA" > public/index.html
  pages: true
  artifacts:
    paths: [public]
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH

pages-readback:
  stage: verify
  image: public.ecr.aws/amazonlinux/amazonlinux:2023
  needs: [pages]
  script:
    - echo "CI_PAGES_URL=$CI_PAGES_URL"
    - sleep 30
    - >
      curl -sS -o /dev/null --cacert /etc/gitlab-runner/certs/ca.crt --max-time 20
      -w 'pages: http=%{http_code} ssl_verify=%{ssl_verify_result} redirect=%{redirect_url}\n' "$CI_PAGES_URL/"
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
```

Access control answers an unauthenticated read with `302` to `https://projects.awsds-pages.internal/auth`, so the read-back's proof is `ssl_verify=0`, not the status. A browser's first visit asks the user to authorize **GitLab Pages**, the OAuth application Omnibus registers at the first reconfigure (scope `api`; for an administrator GitLab warns that it can then act as one); each user authorizes it once.

If rootless BuildKit fails with `operation not permitted` under the runner's `seccomp=unconfined`, verification viii records it and the fallback is rootless Buildah.

### The application template

Stage 8 step 2.2 replaced everything on `awsds/app-etl`'s `main` with [`examples/app-etl/`](../../../examples/app-etl/README.md), and a later change to the template reaches GitLab the same way: steps 1 to 4 on a branch and with a commit message named for the change (pass 4's promotion legs, [`promotion.md`](promotion.md) §H step 2), then the release's own tag (§T there). At step 2.2 three things came first: `awsds/ci-gates` tagged (§G), its commit in the template's `include:` `ref`, and the test runner registered (below). The commands run on the laptop with the tunnel up and git trusting the root (§C step 3), from a checkout of this repository that carries that `ref`.

1. **Clone the project and branch off `main`**, into a directory that does not exist yet (`git clone` refuses one that holds files):

   ```bash
   git clone https://gitlab.awsds.internal/awsds/app-etl.git "$HOME/tmp/app-etl"
   ```

   ```bash
   git -C "$HOME/tmp/app-etl" switch -c application-template
   ```

2. **Swap the files**: the project's tracked files go and the template's tracked files arrive, so nothing untracked comes along (`.venv/`, an `out/`). The archive is written to a file and then extracted, in two steps, so a failed `git archive` cannot hand `tar` an empty input:

   ```bash
   git -C "$HOME/tmp/app-etl" rm -q -r .
   ```

   ```bash
   git archive --format=tar -o "$HOME/tmp/app-etl-template.tar" HEAD:examples/app-etl
   ```

   ```bash
   tar -x -f "$HOME/tmp/app-etl-template.tar" -C "$HOME/tmp/app-etl"
   ```

   ```bash
   git -C "$HOME/tmp/app-etl" add -A
   ```

   ```bash
   git -C "$HOME/tmp/app-etl" commit -m "The application template, in place of the first pipeline (Stage 8 step 2.2)"
   ```

3. **Push the branch**. Its pipeline runs `test`, `secret_detection` with its gate and `pip-audit`, all on the test runner, and offers the manual `gate-without-proxy` (verification xiii):

   ```bash
   git -C "$HOME/tmp/app-etl" push -u origin application-template
   ```

4. **Merge it into `main`** through a merge request. `main`'s pipeline adds `pages`, published at `$CI_PAGES_URL` (**Deploy → Pages**).

5. **Tag the release** on `main`, as a Maintainer, with the build runner up (`make gitlab-up BUILD=1`, §U). The tag pipeline runs `test` and `pip-audit` on the test runner, then `build-image` (the smoke build, then the push as `v0.1.0-<short sha>`) and `scan-gate` (verification iv) on the build runner; the scan gate informs, so its failure leaves the pipeline going (Stage 8 decision 1):

   ```bash
   git -C "$HOME/tmp/app-etl" switch main && git -C "$HOME/tmp/app-etl" pull
   ```

   ```bash
   git -C "$HOME/tmp/app-etl" tag v0.1.0 && git -C "$HOME/tmp/app-etl" push origin v0.1.0
   ```

   The `build-image` job's last line, `== pushed <reference>@sha256:…`, carries the digest, which the job hands to the scan gate and to the bundle job as a dotenv report (`examples/app-etl/.gitlab-ci.yml`).

### The deploy runner

The deploy runner (Stage 8 step 4.3) is a second protected project runner of `awsds/app-etl`, linked to `awsds/dev-env` and locked, with the tag `awsds-deploy` and no untagged jobs. Its instance profile is the only path to the deploy roles, so a job reaches them only by carrying `tags: [awsds-deploy]` on a protected ref of those two projects. The role, the instance profile and the token container are anchors in `production/foundation/`; the host is `production/runners/`'s, `[E]`, raised by `make gitlab-up`, with or without `BUILD=1`, once `deploy_image_digest` is set.

A pipeline is protected or not from the moment GitLab creates it. A ref protected after its pipeline exists leaves that pipeline unprotected: the deploy runner takes none of its jobs (*"no runners for the protected branch"*) and no protected variable reaches them. The fix, in order: the branch under **Settings → Repository → Protected branches** (a branch name under Protected tags leaves the branch unprotected), a stuck job holding a `resource_group` cancelled, then a new pipeline from **Build → Pipelines → Run pipeline** (Stage 18, 2026-10-21).

1. **Create it in GitLab**, as the local administrator: `awsds/app-etl` → **Settings → CI/CD → Runners → Create project runner**: tag `awsds-deploy`, **Run untagged jobs** unchecked, description `awsds-prod-runner-deploy`, **Protected** checked, maximum job timeout `3600`.
2. **Put the token into its container**, as for the build runner:

   ```bash
   aws secretsmanager put-secret-value --profile awsds-infra-prod --region us-west-2 --secret-id awsds-prod-runner-deploy-token --secret-string "$(read -rs T && printf '%s' "$T")"
   ```

3. **Link it to `awsds/dev-env`** and **Lock to current projects**, as step 3 above.

A runner created twice leaves the first one in GitLab with no manager; it is deleted from **Admin → CI/CD → Runners** once the instance has registered under the current token.

**What a deploy job can rely on**:

- the deploy image, `awsds-prod-ecr-deploy@<deploy_image_digest>`, as the default image; an `image:` keyword naming anything outside `awsds-prod-ecr-deploy` is refused by the runner's `allowed_images`, and the runner pulls through the ECR credential helper as the instance role;
- `AWS_CONFIG_FILE=/etc/awsds/aws-config`, mounted read-only: one profile per deploy role (`awsds-deploy-prod`, `awsds-deploy-staging`, `awsds-deploy-devenv-sandbox`, and `awsds-deploy-sandbox-test`, the bundle role of Stage 8 decision 19 that `bundle` runs as), each a `role_arn` with `credential_source = Ec2InstanceMetadata`. A job names the role it acts as with `--profile` or `AWS_PROFILE`, and no credential is exported into its shell;
- `AWS_REGION`, the proxy variables in both cases, and the CA root at `/etc/gitlab-runner/certs/ca.crt`.

**The probe** (Stage 8 verifications ii and iii, answered 2026-10-13) was `deploy-runner-probe`, a job of the first pipeline's `.gitlab-ci.yml`, tag `awsds-deploy`, created only in a pipeline that set `DEPLOY_RUNNER_PROBE` (**Build → Pipelines → Run pipeline**, variable `DEPLOY_RUNNER_PROBE=1`); the first pipeline's five jobs each opened their rules with `- if: $DEPLOY_RUNNER_PROBE` and `when: never`, so the probe ran alone. On `main` it printed the instance role, read through the metadata service, and the role each profile assumes; on an unprotected branch it stayed `pending` under GitLab's stuck notice, which is the protection working, and was cancelled by hand. It leaves `main` with the first pipeline's files (the application template above), and `awsds/app-etl`'s history keeps it.

The first boot assumes each profile once and prints the resulting ARN into `/var/log/awsds-runner-boot.log`, readable through the serial console (§U's command with the Name `awsds-prod-runner-deploy`), then registers as `awsds-prod-runner-deploy-<instance id>`.

### The test runner

The test runner (Stage 8 decision 11) is the one runner that serves an **unprotected** branch: a project runner of `awsds/app-etl`, linked to `awsds/dev-env` and `awsds/ci-gates` and locked, with the tag `awsds-test` and no untagged jobs. Whoever can push a branch can run code on it, so its jobs get nothing: the instance's metadata hop limit is 1, a token's response dies at the docker bridge, and a job container reads no AWS identity. The host's role holds Session Manager, its token and the CA root, read by the boot. Its jobs pull public images through the proxy.

1. **Create it in GitLab**, as the local administrator: `awsds/app-etl` → **Settings → CI/CD → Runners → Create project runner**: tag `awsds-test`, **Run untagged jobs** unchecked, description `awsds-prod-runner-test`, **Protected** unchecked, maximum job timeout `3600`.
2. **Put the token into its container**, as for the build runner:

   ```bash
   aws secretsmanager put-secret-value --profile awsds-infra-prod --region us-west-2 --secret-id awsds-prod-runner-test-token --secret-string "$(read -rs T && printf '%s' "$T")"
   ```

3. **Link it to `awsds/dev-env` and `awsds/ci-gates`** and **Lock to current projects**, as step 3 above.

**What a test job can rely on**: the proxy variables in both cases and the CA root at `/etc/gitlab-runner/certs/ca.crt`; no `ECR_REGISTRY`, no credential helper and no AWS identity. The shared gates name its tag (§G).

The first boot reads the control it exists for, from a container: `no token from a container: the jobs hold no AWS identity` in `/var/log/awsds-runner-boot.log` (§U's console command with the Name `awsds-prod-runner-test`), then registers as `awsds-prod-runner-test-<instance id>`. `./aws/cicd.py` `CI-9` reads the hop limit and the role back.

## G. The gates project

`awsds/ci-gates` holds the security gates every pipeline includes (Stage 8 step 5, decision 10); its content is [`ci-gates/`](../../../ci-gates/README.md) in this repository, reviewed here and pushed there. A pipeline includes it at a commit, so a change to a gate or a baseline reaches a pipeline only when that pipeline's `ref` moves.

1. **Create it**, as the local administrator: group `awsds` → **New project → Create blank project**: name `ci-gates`, visibility **Private**, no README.
2. **Members**: **Manage → Members → Invite a group**: `awsds/data-scientists`, `awsds/deployment-managers`, `awsds/dev-env-stewards` and `awsds/governance-managers` as **Reporter**. `include:project` resolves with the permissions of whoever starts the pipeline, so a persona that cannot read this project cannot run a pipeline that includes it. Only Maintainers change it.
3. **Protection**: **Settings → Repository → Protected branches**: `main`, allowed to push and merge **Maintainers**; **Protected tags**: `gates-v*`, allowed to create **Maintainers**.
4. **Push the files**, from a clone on the laptop with the tunnel up and git trusting the root (§C step 3); the `cp` runs from a checkout of this repository that carries `ci-gates/`:

   ```bash
   git clone https://gitlab.awsds.internal/awsds/ci-gates.git "$HOME/tmp/ci-gates"
   ```

   ```bash
   cp ci-gates/README.md ci-gates/gates.gitlab-ci.yml ci-gates/baselines.gitlab-ci.yml ci-gates/.gitlab-ci.yml "$HOME/tmp/ci-gates/"
   ```

   ```bash
   git -C "$HOME/tmp/ci-gates" add -A
   ```

   ```bash
   git -C "$HOME/tmp/ci-gates" commit -m "gates-v0.1.0: the gates and the decision 1 baselines"
   ```

   ```bash
   git -C "$HOME/tmp/ci-gates" push origin main
   ```

   ```bash
   git -C "$HOME/tmp/ci-gates" tag gates-v0.1.0 && git -C "$HOME/tmp/ci-gates" push origin gates-v0.1.0
   ```

5. **Read the commit back** and write it into each consumer's `include:` `ref`, the tag in the comment beside it; the push's own pipeline runs the gates on the project itself and the baselines' shape check, on the test runner (§K, which links the runner to this project):

   ```bash
   git -C "$HOME/tmp/ci-gates" rev-parse HEAD
   ```

A finding enters a baseline the same way: a commit to this project whose message names who accepted it and why, a new `gates-v*` tag, and each consumer's `ref` moved in a commit of its own (`ci-gates/README.md`).

## M. The image projects, and the infrastructure mirror

Two copies, in opposite directions. The image recipes live in GitLab since Stage 8 decision 16, `awsds/dev-env` and `awsds/deploy-image`, and this repository keeps a copy of each under `gitlab/` ([`gitlab/README.md`](../../../gitlab/README.md)). The infrastructure repository lives on GitHub, and `awsds/infrastructure` is the copy Stage 8 decision 2 made for the deploy jobs; the dev-env pipeline's `register` and `retire` clone nothing since Stage 8 decision 18.

### The copies under `gitlab/`

1. **A change** is a merge request on the GitLab project. After the merge, from a checkout of this repository with the tunnel up, `--dry-run` first lists what the copy gains and loses:

   ```bash
   ./scripts/gitlab-mirror.py --dry-run
   ```

   ```bash
   ./scripts/gitlab-mirror.py
   ```

   Then commit the copy and `gitlab/mirror.json`. `./scripts/check-gitlab-mirror.py` reads the house recipe's `NO_PROXY` and Bedrock settings against the estate, and names the change to make in GitLab when they differ.
2. **A pipeline file is linted before it is pushed**: the project's **Build → Pipeline editor → Validate**, which creates nothing.
3. **The seed**, once: what GitLab did not hold yet was the copy itself, pushed from a clone as the local administrator, from a checkout of this repository carrying it:

   ```bash
   git clone https://gitlab.awsds.internal/awsds/dev-env.git "$HOME/tmp/dev-env"
   ```

   ```bash
   rsync -a --delete --exclude .git gitlab/awsds/dev-env/ "$HOME/tmp/dev-env/"
   ```

   ```bash
   git -C "$HOME/tmp/dev-env" add -A && git -C "$HOME/tmp/dev-env" commit -m "The recipe, moved from AWS-DataScience's images/"
   ```

   ```bash
   git -C "$HOME/tmp/dev-env" push origin main
   ```

   The same for `awsds/deploy-image`, from `gitlab/awsds/deploy-image/`. `./scripts/gitlab-mirror.py` then reads both back unchanged and writes `gitlab/mirror.json`. The seed's first `main` pipeline on `awsds/dev-env` fails at `pip-audit`, on the lock's 73 findings with a fixed version: the gate working, until the release's merge request.

### The infrastructure mirror

1. **Create it**, as the local administrator: group `awsds` → **New project → Create blank project**: name `infrastructure`, visibility **Private**, no README. **Protected branches**: `main`, push and merge **Maintainers**.
2. **Members**: `awsds/deployment-managers` as **Reporter**, since pass 4's first sitting (2026-10-24, the Stage 7 log): Stage 8 decision 2 keeps the mirror as the promotion jobs' reader. `awsds/dev-env-stewards` held that seat until the same day, for the registration job's clone with its job token (`register` and `retire` clone nothing since Stage 8 decision 18).
3. **The job token**: **Settings → CI/CD → Job token permissions → Authorized groups and projects**: `awsds/app-etl`, which replaced `awsds/dev-env` at pass 4's first sitting (2026-10-24), before the first promotion cloned the mirror; `awsds/app-ml`, `awsds/app-genai` and `awsds/app-dbt` since R1 (2026-11-22, the Stage 19 log).
4. **The remote**, once, in the project folder: a second remote, never a second push URL on `origin`, through which every session's push would also go to GitLab and fail while it is stopped:

   ```bash
   git remote add gitlab https://gitlab.awsds.internal/awsds/infrastructure.git
   ```

5. **The push**, `main` alone, from the project folder on `main` after `git pull`, in the same sitting as any merge the pipelines consume:

   ```bash
   git push gitlab main
   ```

   Then [Claude] reads the mirror at `origin/main`'s commit (Lesson 86), since a leg clones the default branch and a stale checkout pushes a stale `main`; the two hashes are equal:

   ```bash
   git ls-remote gitlab refs/heads/main
   ```

   ```bash
   git rev-parse origin/main
   ```

   A job that clones the mirror prints the commit it cloned, so a stale mirror shows in its log; `register` and `retire` clone nothing since Stage 8 decision 18.

### Stage 8 pass 3's session, in order

Ran 2026-10-14 and 2026-10-15 ([Stage 8's log](../../log/log-stage-08-cicd-pipelines.md)), when every `make gitlab-up` raised the build runner.

1. `make hub-up`, then `make gitlab-up BUILD=1`: step 6's tag builds on the build runner.
2. `gates-v0.3.0`: §G step 4 with this repository's four `ci-gates/` files, then the tag, and read its commit back.
3. The seeds of `awsds/dev-env` and `awsds/deploy-image` (above), then `./scripts/gitlab-mirror.py`.
4. Stage 8 step 1.0's owed reading: as the data-scientist persona, a Developer, create the tag `default-v0.0.0` on `awsds/dev-env`; GitLab must refuse it.
5. The release's merge request, as the data-scientist persona, on a branch of `awsds/dev-env`: the lock moved past every finding it can leave, and the `include` moved to `gates-v0.3.0`'s commit. Its pipeline's `pip-audit` reads 8 accepted findings and none blocking.

   ```bash
   uv lock --directory dev-env/python --upgrade-package fsspec --upgrade-package jupyterlab --upgrade-package mako --upgrade-package multidict --upgrade-package notebook --upgrade-package oauthlib --upgrade-package pyjwt --upgrade-package setuptools --upgrade-package sqlparse --upgrade-package torch --upgrade-package torchvision --upgrade-package tornado --upgrade-package urllib3 --upgrade-package virtualenv --upgrade-package werkzeug
   ```

6. The steward merges the merge request and tags the release; [`dev-env.md`](dev-env.md) §B is the order around its gate. The registration runs from the project's own checkout since Stage 8 decision 18 (2026-10-15), so it reads no mirror.

## A. SAML

Stage 7 step 3 makes Identity Center the sign-in; the local administrator (§I) stays as the break-glass. The order:

1. **The application, in the Identity Center console** (step 3.1): the AWS access portal as the **infrastructure user**, account **Identity** (the delegated administrator of IAM Identity Center), permission set **InfrastructureAccess**, the console in `us-west-2`. **IAM Identity Center → Applications → Customer managed → Add application → I have an application I want to set up → Application type: SAML 2.0 → Next**, then every field named (Lesson 16):
   - Display name `GitLab`.
   - **IAM Identity Center metadata**: copy the **IAM Identity Center sign-in URL** (`https://portal.sso.us-west-2.amazonaws.com/saml/assertion/<application id>`) and **download the IAM Identity Center certificate** (PEM). These are the two values step 4 types.
   - **Application properties**: Application start URL `https://gitlab.awsds.internal` (the portal tile), relay state empty, session duration as it comes.
   - **Application metadata → Manually type your metadata values**: Application ACS URL `https://gitlab.awsds.internal/users/auth/saml/callback`; Application SAML audience `https://gitlab.awsds.internal`. Submit.

2. **Attribute mappings** (the application's **Actions → Edit attribute mappings**): `Subject` → `${user:email}`, format `emailAddress`; a second row `email` → `${user:email}`, format `basic`. Save. GitLab reads the first as the NameID and the second as the `email` attribute; without the second the sign-in fails with an empty e-mail.

3. **Assign users and groups**: the four persona groups among the five `sso-group-*` groups (`INV-04`), `sso-group-infrastructure` left out, since GitLab's administrator is the local account.

4. **The two values**, typed once into `saml.auto.tfvars`, which `.gitignore` refuses; the certificate is public, the file is the record. Both are in the application's metadata, the **IAM Identity Center metadata** URL on the application's page (public, no sign-in): the `SingleSignOnService` with the HTTP-POST binding is the sign-in URL and `X509Certificate` the certificate, which is how 2026-10-12's file was written (`curl`, then a parse). The file lives in the project folder's `secrets/` since 2026-10-13, outside every worktree (Lesson 61), and every plan of `production/tooling/` names it with `-var-file=<project folder>/secrets/saml.auto.tfvars`. A plan without it proposes removing the `omniauth` block from the object, and that plan is the signal to add the flag, never a change to apply. Its content:

   ```hcl
   saml_idp_sso_target_url = "https://portal.sso.us-west-2.amazonaws.com/saml/assertion/<application id>"
   saml_idp_cert_pem       = <<-PEM
     -----BEGIN CERTIFICATE-----
     ...
     -----END CERTIFICATE-----
   PEM
   ```

5. **Apply and refresh** (§R): the plan on `production/tooling/` changes the S3 object alone, the rendered `gitlab.rb` gaining `omniauth_enabled`, `omniauth_allow_single_sign_on = ['saml']`, `omniauth_block_auto_created_users = false`, `omniauth_auto_link_saml_user = true` and the `saml` provider (label `AWS Identity Center`, the ACS URL, `idp_cert`, `idp_sso_target_url`, issuer `https://gitlab.awsds.internal`, NameID format `emailAddress`, `attribute_statements email`). Apply, then on the host `sudo awsds-gitlab-refresh`.

6. **Prove it** (step 3.2's user half, verification iii), in a browser profile that holds no other Identity Center session (a sign-in there ends a portal session held as another user), with the tunnel up and the root trusted (§C): `https://gitlab.awsds.internal/users/sign_in` shows the **AWS Identity Center** button; sign in as a data-scientist persona user. GitLab creates the account on the first sign-in and links it by e-mail. Try the portal tile too (the IdP-initiated path). Record which NameID and attribute shape worked, and what the browser did.

7. **After**: add the new users to the persona subgroups of `awsds/` by hand (§I step 7's membership mirroring); keep the local administrator.

A loop at sign-in has two suspects, an untrusted certificate and the browser's policy on a `POST` from Identity Center's public origin to a private host (Lesson 43); the fix for the first is §C, the reading for the second is the browser's own. A refused assertion with the clock named is time: SAML assertions carry a validity window and the host runs `chronyd`. The Identity Center certificate expires; its date is read from the file (`openssl x509 -noout -enddate`) and a rotation re-enters step 4.

## V. The instruments

| Instrument | Reads |
|---|---|
| `./aws/supplychain.py` | the host and its `[D]` state (`SC-1`), the groups (`SC-2`), the anchors (`SC-3`), the repositories (`SC-4`, `SC-5`), CodeArtifact (`SC-6`), the consumer reads (`SC-7`), the leaves' runway (`SC-8`), the root parameter (`SC-9`), the runner (`SC-10`), the proxy configuration (`SC-11`: the bypass literal against `egress/`'s list, the deployed `gitlab.rb`'s four env blocks, a runner's bootstrap while one exists), the cache's first pull (`SC-12`), the newest backup's release against `gitlab_ce_version` (`SC-13`) |
| `./aws/proxy.py` | the proxy and its planes, `PX-1`..`PX-4` |
| `./aws/egress.py` §6 | what is still up at the session's end — a forgotten build runner is 0.2117 USD/h, the deploy and test runners 0.0188 each |
| the help page | the release the host runs now, with no GitLab sign-in: `https://gitlab.awsds.internal/help` publishes `gon.revision` to an anonymous visitor, matched against `gitlab-foss`'s tag on gitlab.com (`ecff27ae760` is `v19.4.2`, read 2026-10-16); `SC-13`'s reading is as old as the newest backup |
| `./scripts/check-gitlab-pins.py` | offline, in `make check` and the commit gate: `gitlab_ce_version`'s major.minor against `gitlab_runner_version`'s |

---

*Runbooks: [dev-env](dev-env.md) · [terraform-changes](terraform-changes.md) · [vpn](vpn.md) · Images: [`gitlab/awsds/dev-env/README.md`](../../../gitlab/awsds/dev-env/README.md) · Stage: [Stage 7](../stages/stage-07-gitlab-runners-ecr.md)*
