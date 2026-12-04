# D5 — SageMaker internet restriction mechanism

**Status:** Decided (2026-08-07): **build both and compare, in Stage 6** — re-scoped 2026-08-25 by the
user's clarification: D5 governs the egress of the SageMaker-managed compute, never the client's machine

**Amended 2026-09-05:** the *comparison* is withdrawn — [D38](D38-single-egress-hub.md) settles it by construction. A spoke has no default route at all (design B's shape), so the compute reaches the internet only by addressing the institutional proxy, and "design A versus design B" reduces to the length of that compute's source-scoped allow-list on the proxy. Stage 6's steps 4-6 are records in [6a](../stages/stage-06a-unified-studio.md); the build is [6c](../stages/stage-06c-networking-hub.md).

**In one line:** Two egress designs for the SageMaker compute, behind a switch and compared: (A) NAT plus a small allowlist, (B) internet fully blocked — and whatever either allows still crosses the institution's single HTTP/HTTPS proxy.

**Related decisions:** [D6](D06-dlp-approach.md) (the client plane's egress is its territory)

**Referenced by stages:** [Stage 3](../stages/stage-03-networking.md), [Stage 6](../stages/stage-06a-unified-studio.md), [Stage 8](../stages/stage-08-cicd-pipelines.md), [Stage 11](../stages/stage-11-dlp.md)

---

## Rationale and consequences

Two designs rather than one mechanism, implemented behind a switch and evaluated against each other — see `docs/plan/architecture.md` §4.3. **(A) Limited internet:** NAT plus an allowlist, using Route 53 Resolver DNS Firewall and/or a Squid proxy. **(B) No internet:** no NAT at all for the SageMaker subnets; packages arrive through CodeArtifact (upstream to the public repositories) and ECR pull-through cache, everything else through VPC endpoints. AWS Network Firewall (~USD 290/month) stays documented as the enterprise variant of (A) but is not built. The user's stated reservation about (B) is recorded in `docs/plan/architecture.md` §4.3: CodeArtifact does not cover every language this environment needs.

**Re-scoped 2026-08-25** (the user's clarification; `docs/plan/objectives.md` carries it as requirement).
Consequences, each correcting a reading some file had made:

1. D5's subject is **one plane of two.** The estate has a *client plane* — the laptop, whose internet
   runs through the cloud's egress under an institutional HTTP/HTTPS proxy while it is on the monitored
   VPN profile, monitored but broad (D6, D39, Stage 11) — and a *compute plane*, the SageMaker-managed
   compute this decision restricts. The two designs apply to the compute plane only. The **SMUS portal's
   public-internet requirements** (AWS's network-isolation page, its public-internet-access tables) are
   the client plane's to serve: the browser loads them from whatever network the laptop is on, so neither
   (A) nor (B) is measured against the portal. This corrects the 2026-08-24 reading in `docs/plan/architecture.md` §4.3 that
   called the portal "a hard limit of (B)" — the limit was real, the plane was wrong.
2. The (A)/(B) gap is smaller than the two names suggest: with an internet whitelist as the
   mechanism, (B) is the empty list and (A) a short one (package registries, perhaps data providers).
   Both reach the *intranet* — the private zones, GitLab included — identically; internet is the only
   axis they differ on.
3. **One egress, one proxy, two filters.** The whole cloud converges on a single internet egress point
   with a single HTTP/HTTPS proxy; even a name on the compute's whitelist crosses it. The re-scope read the
   compute's effective filter as the intersection of the institutional proxy's list and SageMaker's
   stricter one, with per-account NATs as the lab's interim shape. [D38](D38-single-egress-hub.md) closed
   open question 23, how they converge, on 2026-09-05: one Squid proxy in the hub, no NAT, and one
   allow-list per source, the Sandbox range's being SageMaker's stricter list, so a name a person may reach
   is not thereby reachable from a notebook (D38, "What the filters become"). The L7 options priced in
   `docs/plan/architecture.md` §4.3a answer a stated requirement.

---

*Index: [decisions/INDEX.md](INDEX.md) · Plan core: [GENERAL_PLAN.md](../../GENERAL_PLAN.md)*
