variable "env" {
  description = "The <env> name token (docs/plan/conventions.md) - builds every name here. Not the Environment tag, which the caller's provider default_tags applies."
  type        = string
  nullable    = false
}

variable "vpc_id" {
  description = "The foundation/ VPC - read by the caller through terraform_remote_state, never pasted (Lesson 3)."
  type        = string
  nullable    = false
}

# No NAT gateway and no route (6c step 5.1): under D38 the estate has one internet exit, an
# explicit proxy in the hub, and no private tier carries a default route. Step 5.9 keeps a NAT
# gateway as a contingency - for a named service that needs the internet and cannot be told about
# a proxy, in that service's own VPC, with its own cost row and a removal trigger. Bringing it back
# means re-adding the NAT resources for one caller, which is the friction the contingency wants.

variable "name_suffix" {
  description = "Distinguishes egress sets inside one account: names become awsds-<env>-<suffix>-*. Empty for a single-VPC account, which is every account but Production."
  type        = string
  default     = ""
  nullable    = false
}

variable "endpoint_subnet_id" {
  description = "The one subnet every interface endpoint lands in - single AZ (D9, step 8.5): two AZs doubles the largest hourly line item, and a resource in the other AZ still resolves and reaches it. The caller picks the private subnet of the first authored zone."
  type        = string
  nullable    = false
}

variable "endpoint_security_group_id" {
  description = "foundation/'s endpoint SG (step 2.4) - TCP/443 from the VPC CIDR, attached to every interface endpoint here."
  type        = string
  nullable    = false
}

# The core is what a VPC running a SageMaker app, a job or a workflow worker calls, read from
# CloudTrail's vpcEndpointId and AWS/PrivateLinkEndpoints on 2026-12-01 over 2026-09-07 to
# 2026-11-24. `ecr.api` and `ecr.dkr` are not in it: SageMaker pulls a space's and a job's image
# from AWS's side, and none of Sandbox's 6,043 ECR events or Staging's 2,079 passed an endpoint of
# the VPC. `lakeformation` is: a Glue job on a project's VPC connection vends its credentials
# through it (`GetDataAccess`: Sandbox on 2026-11-14, Staging 22 calls, VPC-Workloads 48).
#
# A caller whose role differs overrides the list: production/egress, whose GitLab host and runners
# pull images through `ecr.*` and call no data plane.
variable "core_services" {
  description = "The common core: identity, logging, keys and the data plane - without athena or glue no query executes (D13), and a Glue job on a VPC connection vends its Lake Formation credentials through lakeformation. A caller whose role differs overrides it."
  type        = list(string)
  default     = ["sts", "logs", "kms", "athena", "glue", "lakeformation"]
}

variable "extra_services" {
  description = "The per-account-role adds of step 8.3 - authored in each caller, because the list being different per role is the point: one list everywhere was wrong in both directions. Short service tokens ('sagemaker.api'); the region prefix is built here. Every entry is ~USD 0.010/h for the whole session."
  type        = list(string)
  default     = []
}

# ------------------------------------------------- the optional groups (6c step 5.3, user decision)
#
# With no default route in a private tier, a call to a blueprint's service whose endpoint is missing
# reaches the proxy: an `.amazonaws.com` name leaves as a public call carrying neither aws:SourceVpc
# nor aws:SourceVpce, and an `.api.aws` name is refused (endpoints.tf, docs/NETWORK.md). The estate
# keeps the optional blueprint families enabled (the user's decision, 2026-09-06) and controls their
# endpoints here.
#
# Empty is the default and it is the decision: `make up` with no groups creates no optional
# endpoint, so the cost of a family nobody is using that day is zero. `make up ENV=<x>
# GROUPS=bedrock-base` turns one on for that apply.
#
# It is per apply of one account's egress/ slice, not per project and not per person - while a
# group is on, it is on for everyone in that account. Nothing turns it off: the guard is that this
# slice is [E] and comes down with the session, not that anybody remembers.
#
# The map lives in the module and not in the callers (Lesson 33): hand-kept copies of "which
# endpoints does Bedrock need" would diverge on the first addition, and the failure mode is an
# account where a blueprint half-works.
variable "optional_service_groups" {
  description = "Which optional endpoint families to create, by group name. Empty by default - no optional endpoint exists unless a group is named. Threaded from `make up ENV=<x> GROUPS=a,b` through TF_VAR_optional_service_groups. Each group is ~USD 0.010/h per endpoint for the whole session (docs/PRICING.md 8)."
  type        = list(string)
  default     = []

  validation {
    # A closed list, because the failure of an unknown name is silent: a group nobody defined
    # contributes no endpoints, the apply succeeds, and the blueprint fails on first use exactly
    # as it would have with no flag at all. `make up GROUPS=bedrok` must be a plan error.
    condition     = alltrue([for g in var.optional_service_groups : contains(["bedrock-base", "bedrock-agent", "bedrock-agentcore", "emr", "mlflow", "mwaa", "redshift", "s3tables", "sagemaker-runtime"], g)])
    error_message = "optional_service_groups admits only: bedrock-base, bedrock-agent, bedrock-agentcore, emr, mlflow, mwaa, redshift, s3tables, sagemaker-runtime. An unknown name would contribute nothing and fail silently at first use."
  }

}

# Narrow one endpoint's policy to a list of actions (Stage 6e step 4.4). Keyed by the short service
# name - `bedrock-runtime`, not the full `com.amazonaws.<region>.bedrock-runtime` - which is the key
# every other map in this module uses.
#
# Default empty, and the default is the decision: an endpoint nobody names keeps `Action = "*"`
# under the organization condition (step 9). This variable adds a second axis to that document for
# the endpoints where a caller has an argument for one; it never widens, because the organization
# condition is untouched.
#
# It narrows the door, not the caller. An action absent here cannot traverse this endpoint at all,
# whatever an identity policy allows, and an SDK call nobody thought of gets no response and no
# denial that names this policy. Name only actions a consumer is known to make.
variable "endpoint_action_scopes" {
  description = "Per-endpoint action allow-list for the interface endpoint policy: short service name => list of actions. Endpoints not named here keep Action=* under the organization condition."
  type        = map(list(string))
  default     = {}

  validation {
    condition     = alltrue([for _k, v in var.endpoint_action_scopes : length(v) > 0])
    error_message = "an empty action list would emit `Action = []`, which denies everything through that endpoint while reading like a policy that was left blank. Omit the key instead."
  }
}

variable "dns_firewall" {
  description = "Attach the Route 53 Resolver DNS Firewall to this VPC. This flag is the only gate, and a caller gets exactly what it asks for. The firewall closes the recursive resolver as an exfiltration channel (6c step 5.7), a job that exists with or without a default route; filtering the internet is the proxy's allow-list. False in a VPC that hosts the proxy, which must resolve everything it is asked to fetch."
  type        = bool
  default     = false
}

variable "firewall_domain_redirection_action" {
  description = "How the ALLOW rule treats a CNAME/DNAME chain. INSPECT_REDIRECTION_DOMAIN (the API default, and this module's) evaluates every domain in the chain, so a hop that is not listed blocks the lookup. TRUST_REDIRECTION_DOMAIN evaluates the queried name only and trusts the chain beneath it. Declared by the caller, like the list it governs."
  type        = string
  default     = "INSPECT_REDIRECTION_DOMAIN"

  # The default is the stricter reading, the same argument the empty allow-list is built on. A
  # caller who never thought about this field gets the behaviour where nothing resolves unless the
  # whole chain was reasoned about; a caller who wants the chain trusted says so, in its own slice,
  # where the reach of that account is decided.
  #
  # It is a variable because the two values are not ranked: they answer different questions.
  # INSPECT asks "does every name this lookup touches belong to a set I enumerated" - the right
  # question for a slice reaching a small number of first-party hosts, and the only one that
  # survives a listed name whose owner is compromised. TRUST asks "did my tool ask for a name I
  # approve of", which is what an allow-list of hostnames means to the person writing it, and
  # the only workable question once artifact hosts are involved. An account answers the one that
  # matches what it reaches.
  #
  # The field is per rule: dns-firewall.tf puts it on the ALLOW rule only.
  validation {
    condition     = contains(["INSPECT_REDIRECTION_DOMAIN", "TRUST_REDIRECTION_DOMAIN"], var.firewall_domain_redirection_action)
    error_message = "firewall_domain_redirection_action is INSPECT_REDIRECTION_DOMAIN or TRUST_REDIRECTION_DOMAIN - the two values the Route 53 Resolver API defines, nothing else."
  }
}

variable "dns_firewall_allow_domains" {
  description = "The allow-list, declared by the caller. Empty by default, and an empty list means the firewall creates no ALLOW rule at all - every lookup in the VPC returns NXDOMAIN. Under TRUST_REDIRECTION_DOMAIN an entry is the name a tool queries and never a CNAME target - listing a hop is a widening, not a safety net. Under INSPECT_REDIRECTION_DOMAIN, the default, every hop of the chain must be listed."
  type        = list(string)

  # Empty by design, and the default is the policy. The list is not a property of the mechanism,
  # it is a property of what a particular account is allowed to reach: holding it here would mean
  # a module tag bump to change one account's reach, and a silent inheritance for any caller that
  # never thought about it. The cost: each caller carries its own list, the lists can diverge, and
  # nothing mechanical compares them.
  #
  # What a caller must satisfy before adding a name; dns-firewall.tf's header carries the
  # mechanism. Under TRUST_REDIRECTION_DOMAIN the firewall inspects the name that was queried and
  # trusts whatever chain it resolves through, and the rule is one line:
  #
  #     List the name your tools ask for. Never list a redirection target.
  #
  # A hop on this list is not harmless redundancy. The trust is scoped to a single query
  # transaction, so a redirection target is unreachable on its own - unless somebody lists it,
  # which is what would make `dualstack.j2.shared.global.fastly.net` resolvable for anything
  # that cares to ask. Every hop removed from a list is a narrowing.
  #
  # What to check before adding a name: only that the name answers at all, and that you meant to
  # reach its owner.
  #
  #     dig +noall +answer <name>     # +short hides the record TYPE, and the type is the answer
  #
  # A CNAME row is not a disqualification - it is information about who you are trusting. Of the
  # three shapes a name can have (flat, same-namespace CNAME, CNAME into a shared CDN) only the
  # third is worth a second thought: `fastly.net`, `cloudfront.net`, `cdn.cloudflare.net`,
  # `fastlydns.net` and `awsglobalaccelerator.com` are multi-tenant, so the bytes come from a
  # host shared with everyone.
  #
  # Under the API default, INSPECT_REDIRECTION_DOMAIN, every hop has to be listed: eight of the
  # nine external names measured on 2026-08-23 resolved only because their authoritative side
  # flattened the CDN behind an A record served under the queried name (`dig`, `whois` on the
  # answer address, response headers), a switch a third party can turn off unannounced (EXC-05).
  # TRUST_REDIRECTION_DOMAIN removes that dependency.
  default = []
}
