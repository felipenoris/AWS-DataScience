# Route 53 Resolver DNS Firewall (Stage 6 step 4.1, 6c step 5.7). Filtering the internet is the
# proxy's allow-list under D38, and the proxy resolves the names its clients fetch. The firewall
# closes the VPC's recursive resolver as an exfiltration channel, which exists with or without a
# default route.
#
# Cost: ~USD 0.03/month for the domain lists plus USD 0.60 per million queries (measured,
# docs/PRICING.md 7).
#
# The firewall and its query log are [E] with the rest of the slice, beside the interface
# endpoints whose names the coverage precondition reads (no-proxy.tf): `make down` destroys the log
# group and the blocked-lookup evidence with it. Read the blocked lookups during the session.

locals {
  # The firewall is on where the caller says so, and nowhere else: closing the resolver does not
  # depend on a default route (6c steps 5.1 and 5.7).
  dns_firewall_enabled = var.dns_firewall

  # An empty allow-list is a valid configuration and this module's default, so the allow half
  # is gated on the list having content rather than on the firewall being on. With no names, no
  # ALLOW rule is created at all and the catch-all below is the only rule in the group: every
  # lookup in the VPC returns NXDOMAIN, so a caller who forgets the list gets a closed door.
  # Built this way rather than by passing `domains = []`, because a domain list with no entries
  # is not something to rely on the API accepting.
  dns_firewall_allow_enabled = local.dns_firewall_enabled && length(var.dns_firewall_allow_domains) > 0
}

# The allow-list. The default is empty and every caller declares its own set; what an entry has to
# satisfy is in variables.tf.
#
# How an entry is matched. AWS's pages allow `*` only as an entry's first character and say nothing
# on what it matches (SUP-075). Callers list a name and its `*.name` both, which covers the name
# whichever way the firewall reads the wildcard. A pair has been seen covering a name two labels down
# (`sts.<region>.amazonaws.com` under `amazonaws.com` and `*.amazonaws.com`, 2026-08-23); what either
# entry matches alone was never isolated. A wildcard never crosses into a sibling registrable domain.
#
# How a chain is matched is the ALLOW rule's `firewall_domain_redirection_action`, the caller's;
# the module keeps the API's default:
#
#   INSPECT_REDIRECTION_DOMAIN   the default - evaluate every domain in the chain
#   TRUST_REDIRECTION_DOMAIN     evaluate the first domain only, trust the rest of the chain
#
# Under INSPECT a listed name whose CNAME target is not also listed is blocked, and the query log
# reports the block against the original name with the catch-all list id, which reads exactly like
# "that name was not on the allow-list" and is not (SUP-077, measured 2026-08-23): `blobs.duckdb.org`
# (A records) resolved while `index.crates.io` (CNAME to Fastly) did not. Listing `*.fastly.net`,
# `*.cloudfront.net` or `*.cdn.cloudflare.net` to repair that would end this control: anyone can
# publish into those namespaces.
#
# TRUST holds inside one query transaction (SUP-077, read, not measured). A process that queries
# the redirection target itself - `dualstack.j2.shared.global.fastly.net` - is evaluated as an
# independent query, matches nothing on the allow-list and falls to the catch-all, so a caller
# gains the hosts it lists without the namespace they sit in. The control then rests on who owns
# each listed name: a hostile or compromised authoritative side can point the chain anywhere and
# the firewall follows. That was already true of an A record, so the delta is narrow.
#
# The firewall sees only what the VPC resolver answers. A process that already knows an address
# never asks it, and one that asks another resolver - `1.1.1.1:53`, or DoH on 443 - is not
# inspected here; those paths are D38's routes and proxy to close.
#
# The list rule for a caller that passes TRUST: list the name your tools query, and never a
# redirection target - listing one is what makes the CDN name resolvable on its own. A caller left
# on the default lists every hop, and the whole chain is the unit.
resource "aws_route53_resolver_firewall_domain_list" "allow" {
  count = local.dns_firewall_allow_enabled ? 1 : 0

  name    = "${local.name_prefix}-egress-allow"
  domains = var.dns_firewall_allow_domains

  tags = { Name = "${local.name_prefix}-egress-allow" }

  # Every interface endpoint this VPC pays for must be resolvable in it (6c step 5.7). The list
  # is computed in no-proxy.tf from the same reading NO_PROXY is built from, and the argument is
  # there: a shrinking allow-list is how a paid endpoint becomes an NXDOMAIN, and NXDOMAIN reads
  # as a network fault rather than as a policy decision.
  #
  # Two preconditions, because the two readings answer at different times and only one can be
  # trusted to answer early. `declared` reads the service's canonical name from a data source and
  # therefore fails in the plan of a VPC that does not exist yet; `served` reads every name the
  # endpoints answer for and is (known after apply) until they do. Keeping only the second would
  # put the whole guard behind an apply on every new spoke (Lesson 39, measured on staging/egress
  # 2026-09-09). Each message names its reading, so a failure says which half found it and
  # whether a plan or an apply was the earliest it could have been found.
  lifecycle {
    precondition {
      condition     = length(local.dns_firewall_uncovered["declared"]) == 0
      error_message = "dns_firewall_allow_domains does not cover ${join(", ", local.dns_firewall_uncovered["declared"])} - this VPC DECLARES an interface endpoint whose canonical private DNS name the firewall would block. Add the family, or drop the endpoint. (declared reading: the service's own name, checked at plan time.)"
    }

    precondition {
      condition     = length(local.dns_firewall_uncovered["served"]) == 0
      error_message = "dns_firewall_allow_domains does not cover ${join(", ", local.dns_firewall_uncovered["served"])} - an interface endpoint in this VPC ANSWERS for that name and the firewall would block it. Add the family, or drop the endpoint. (served reading: aws_vpc_endpoint.dns_entry, so this one can only be checked once the endpoints exist.)"
    }
  }
}

# The catch-all. `*` matches every name, which turns the rule group into a default-deny instead of
# a list of blocked sites (Lesson 5).
#
# `"*."` rather than `"*"` (EXC-04, SUP-315): Route 53 Resolver returns every domain-list entry as an
# FQDN - `list-firewall-domains` returns `pypi.org.`, `*.amazonaws.com.` and, for this list, `*.` -
# and an undotted entry makes the provider re-issue `UpdateFirewallDomains` on every apply:
# `terraform plan` read `0 to add, 2 to change` right after a successful apply. Measured on a live
# Sandbox list on 2026-09-06: with the caller's ten entries dotted and this one still bare, the plan
# went from `2 to change` to `1 to change`.
resource "aws_route53_resolver_firewall_domain_list" "everything" {
  count = local.dns_firewall_enabled ? 1 : 0

  name    = "${local.name_prefix}-egress-everything"
  domains = ["*."]

  tags = { Name = "${local.name_prefix}-egress-everything" }
}

resource "aws_route53_resolver_firewall_rule_group" "this" {
  count = local.dns_firewall_enabled ? 1 : 0

  name = "${local.name_prefix}-egress"

  tags = { Name = "${local.name_prefix}-egress" }
}

# Priority is evaluation order, ascending: the allow-list is consulted first and the catch-all
# only sees what it did not match. Reverse them and every lookup is blocked, including the ones
# on the list.
#
# With no names this rule does not exist and the group holds the catch-all alone - the
# closed-door default described on `dns_firewall_allow_enabled` above.
resource "aws_route53_resolver_firewall_rule" "allow" {
  count = local.dns_firewall_allow_enabled ? 1 : 0

  name                    = "allow-listed-names"
  action                  = "ALLOW"
  firewall_domain_list_id = aws_route53_resolver_firewall_domain_list.allow[0].id
  firewall_rule_group_id  = aws_route53_resolver_firewall_rule_group.this[0].id
  priority                = 100

  # The caller's value (variables.tf); the module defaults to INSPECT_REDIRECTION_DOMAIN, the API's
  # own default. It goes on this rule and not on the catch-all: `*` matches at the first domain of
  # every query, so the block rule never has a chain left to inspect.
  firewall_domain_redirection_action = var.firewall_domain_redirection_action
}

# NXDOMAIN rather than NODATA: a blocked lookup reads as "no such host", which every tool reports
# clearly, rather than as an empty answer, which several retry against for a minute first.
resource "aws_route53_resolver_firewall_rule" "block_everything_else" {
  count = local.dns_firewall_enabled ? 1 : 0

  name                    = "block-everything-else"
  action                  = "BLOCK"
  block_response          = "NXDOMAIN"
  firewall_domain_list_id = aws_route53_resolver_firewall_domain_list.everything[0].id
  firewall_rule_group_id  = aws_route53_resolver_firewall_rule_group.this[0].id
  priority                = 200
}

resource "aws_route53_resolver_firewall_rule_group_association" "this" {
  count = local.dns_firewall_enabled ? 1 : 0

  name                   = "${local.name_prefix}-egress"
  firewall_rule_group_id = aws_route53_resolver_firewall_rule_group.this[0].id
  vpc_id                 = var.vpc_id
  priority               = 101

  tags = { Name = "${local.name_prefix}-egress" }
}

# ----------------------------------------------------------------- the block, made readable
#
# A block nobody can see is indistinguishable from a network fault (Lesson 13). Resolver query
# logging writes the rule action beside the name.

resource "aws_cloudwatch_log_group" "dns_firewall" {
  # checkov:skip=CKV_AWS_158:default (AWS-managed) encryption - the same call Stage 3 made for the flow logs; this group holds DNS names, and it is [E]
  # checkov:skip=CKV_AWS_338:retention is 30 days, matching Stage 3 decision 3 - a session debugging log, not an audit trail, and the group is [E] anyway
  count = local.dns_firewall_enabled ? 1 : 0

  name              = "/awsds/${var.env}/dns-firewall"
  retention_in_days = 30
}

resource "aws_route53_resolver_query_log_config" "this" {
  count = local.dns_firewall_enabled ? 1 : 0

  name            = "${local.name_prefix}-egress"
  destination_arn = aws_cloudwatch_log_group.dns_firewall[0].arn

  tags = { Name = "${local.name_prefix}-egress" }
}

resource "aws_route53_resolver_query_log_config_association" "this" {
  count = local.dns_firewall_enabled ? 1 : 0

  resolver_query_log_config_id = aws_route53_resolver_query_log_config.this[0].id
  resource_id                  = var.vpc_id
}
