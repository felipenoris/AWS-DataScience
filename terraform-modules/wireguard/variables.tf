# Inputs. Nothing here is an address the module chooses: the VPC facts arrive from the caller's
# [P] slice through terraform_remote_state, the client range from the generated tfvars
# (scripts/tfhygiene/backend.py), and the public keys from the caller's roster. A literal in this
# file would be a copy of one of those three (Lesson 14).

variable "env" {
  description = "The <env> name token (docs/plan/conventions.md) - builds every name here, including the awsds-<env>-vpn Name tag that scripts/slices.py and ./aws/vpn.py both find the host by. Not the Environment tag, which the caller's provider default_tags applies."
  type        = string
  nullable    = false
}

variable "public_subnet_ids" {
  description = "The public subnets of the caller's [P] slice, by zone ID. The host lands in one of them - it is the tunnel endpoint, so it needs an address the internet can reach."
  type        = map(string)
  nullable    = false
}

variable "zone_ids" {
  description = "The authored zone ids (scripts/tfhygiene/backend.py) - zone_index picks one."
  type        = list(string)
  nullable    = false
}

# t4g.nano capacity was measured absent in one of this region's zones during Stage 3 -
# Server.InsufficientInstanceCapacity, after 25 minutes of provider retry. The knob outlived the
# move to x86_64: a zone's pool short of a size is not a property of an architecture.
variable "zone_index" {
  description = "Which authored zone the host lands in. Everything this host consumes is AZ-free - the Elastic IP, the security group, the internet gateway and the S3 gateway endpoint all belong to the VPC rather than to a zone - so moving it is a one-variable retry rather than a redesign. See the note above for what made that necessary."
  type        = number
  default     = 0

  validation {
    condition     = var.zone_index >= 0 && var.zone_index < length(var.zone_ids)
    error_message = "zone_index must be an index into zone_ids."
  }
}

variable "security_group_id" {
  description = "The caller's [P] WireGuard security group (step 2.2) - created there, not here, because GitLab's rule in production/tooling/ admits it by ID from another VPC, and a group a rebuild can replace is not worth referencing."
  type        = string
  nullable    = false
}

variable "eip_allocation_id" {
  description = "The caller's [P] Elastic IP allocation (step 2.1). Associated here and allocated there: every client `.conf` pins the address as its `Endpoint`, so it must survive an instance replacement."
  type        = string
  nullable    = false
}

variable "peer_cidr" {
  description = "The client range, from the allocation table through the generated tfvars (step 4.2, Stage 3 decision 1). The host takes .1 of it. The instance masquerades it (see the user data) toward every destination but no_masquerade_cidrs, the only addresses inside AWS that see it; beyond those, its one job is not colliding with a home or cafe LAN."
  type        = string
  nullable    = false

  validation {
    condition     = can(cidrhost(var.peer_cidr, 1))
    error_message = "peer_cidr must be a CIDR block."
  }
}

# ---------------------------------------------------------------------------- the keys
#
# Both sides of every key pair are generated on a laptop and never by Terraform (steps 4.1,
# 4.3): a `tls_private_key` resource would put the key in state and make it a thing Terraform
# rotates. What arrives here is the public half of each client (the caller's tracked roster)
# and a pointer to the host's private half - the [P] Secrets Manager secret the caller's [P]
# slice owns (the third design review, 2026-08-16). The value itself never enters
# Terraform anywhere: the user writes it at enrollment, the instance reads it at first boot
# with its own role.

# ------------------------------------------------------------------------- the IPv6 half

variable "peer_cidr_v6" {
  description = <<-EOT
    The tunnel's IPv6 ULA prefix, or "" for an IPv4-only tunnel (the shape until 2026-09-07).

    The prefix does not carry IPv6 traffic. This estate has no IPv6 anywhere: all five VPCs are
    IPv4-only, measured, so this host has no IPv6 uplink and nothing it forwards could reach an
    IPv6 destination. What the prefix buys is that `AllowedIPs = ::/0` in a client config becomes
    real. Measured 2026-09-07 on a live client: `wg-quick` installs routes only for the address
    families the interface has an address in, so with an IPv4-only `Address` line the `::/0` was
    inert - no IPv6 route into the tunnel, and every IPv6-capable application on the device went
    straight out of its own uplink, outside the tunnel, outside the proxy, outside the access log.
    Nine established connections were doing exactly that when it was found.

    The effect is to close a leak, not to open a path: with the prefix set, IPv6 enters the tunnel
    and is rejected here, beside the IPv4 that is not RFC1918.

    It is not a control against the device's owner. `AllowedIPs` on the client side is a routing
    directive: whoever holds the laptop can delete the IPv6 `Address` line and have IPv6 leave the
    tunnel again. Nothing on a WireGuard server can compel a peer to send it traffic. For the
    traffic that enters the tunnel the enforcement point is the proxy: its access log, its global
    denies and the tunnel plane's deny list (production/networking/hub-anchors.tf). The
    institutional answer to the client half is an MDM profile the owner cannot edit
    (institutional-delta.md).
  EOT
  type        = string
  default     = ""

  validation {
    # A ULA, and the check is about the failure mode rather than about purity. A globally routable
    # prefix here would put addresses on a tunnel that has no path to the internet, and the symptom
    # would be a device preferring IPv6 for a destination it can then never reach - Happy Eyeballs
    # papering over it inconsistently. `fd00::/8` is the range RFC 4193 reserves for exactly this.
    condition     = var.peer_cidr_v6 == "" || startswith(lower(var.peer_cidr_v6), "fd")
    error_message = "peer_cidr_v6 must be a ULA prefix (fd00::/8) or empty - a routable prefix on a tunnel with no IPv6 path is a destination nothing can reach."
  }
}

variable "peers" {
  description = "One entry per person per device, keyed by a name that reads in `wg show` output (e.g. \"felipe-laptop\"). Revoking a device is deleting one entry, which is the price D4 accepted when it turned down Identity Center integration - so the shape has to make that a one-line diff. A map and not a list, deliberately: `host` is authored per peer rather than derived from position, so removing an entry cannot renumber everybody else's tunnel address and silently invalidate their client configs."
  type = map(object({
    public_key = string
    host       = number
  }))
  nullable = false

  validation {
    condition     = alltrue([for p in var.peers : p.host >= 2])
    error_message = "host must be 2 or greater - .1 of peer_cidr is the WireGuard server itself."
  }

  validation {
    condition     = length(distinct([for p in var.peers : p.host])) == length(var.peers)
    error_message = "two peers share a host number - each device needs its own address in peer_cidr."
  }

  validation {
    condition     = alltrue([for p in var.peers : can(regex("^[A-Za-z0-9+/]{43}=$", p.public_key))])
    error_message = "public_key must be a base64 WireGuard key (44 chars, ending in '='): `wg genkey | wg pubkey`."
  }
}

variable "host_key_secret_arn" {
  description = "The [P] Secrets Manager secret holding the server's private key (step 2.2a; decision 4, third review) - the ARN alone, never the value. The key is in a secret rather than generated on first boot because every client config pins the server's public key as well as its address: a key that lived only inside the instance would be destroyed by the next AMI drift or user-data edit and would break every client at once, silently - Lesson 4 in a [D] resource. And it is a pointer rather than a key variable so that neither state nor user data carries the secret: the instance fetches the value at first boot with its own role (iam.tf grants GetSecretValue on exactly this ARN; the secret's resource policy admits nobody else but InfrastructureAccess). The consequence to know: a new value changes nothing Terraform can see, so rotation is put-secret-value plus a deliberate -replace of the instance (the keys runbook, procedure C)."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^arn:aws[a-z-]*:secretsmanager:", var.host_key_secret_arn))
    error_message = "host_key_secret_arn must be a Secrets Manager secret ARN (foundation/'s wireguard_host_key_secret_arn output)."
  }
}

# ------------------------------------------------------------------ shape and observability

variable "instance_type" {
  description = "D4's shape - the smallest burstable there is - on the architecture main.tf's AMI pins, x86_64 since 2026-08-20 (t4g.nano, arm64, before). Measured at 0.0052 USD/h in this region, +23.8% on the Graviton shape it replaced (docs/PRICING.md 8, both rows read the same day; Lesson 6). A nano finishes its first boot only with user-data.sh.tftpl's step (0), a 1 GiB swap file and update-motd masked, in the module since wireguard-v0.8.1: without it, dnf was OOM-killed on the AL2023 repository's metadata (v0.7.0, 2026-11-21). A variable rather than a literal so a capacity or throughput finding is a one-line change - not an invitation to grow it. The value must match the image: this module validates nothing here, deliberately - a size list belongs with the caller that selects from it, and the caller's own validation is the closed list. What decides which family is admissible is the SSM parameter in main.tf and nothing else, so moving that line is what moves this default, in that order."
  type        = string
  default     = "t3.nano"
}

# --------------------------------------------------------- forwarding and masquerade (D38)
#
# This host is no NAT for a private tier (6c step 4.7): under D38 the way out is the explicit
# proxy, and these two inputs shape what the tunnel reaches and what the proxy sees.

variable "forward_destinations" {
  description = "Where a tunnel packet may be forwarded - and empty, the default, means anywhere, the behaviour every reading before 2026-09-06 was taken under. A non-empty list makes wg0's PostUp accept `-i wg0` only toward these ranges and REJECT the rest. Why it exists: under D38 a VPN client is a private-network client - its whole internet crosses the proxy, by name, over an explicit HTTP CONNECT - so a packet from the tunnel addressed straight at a public IP is either a misconfigured client or an attempt to walk around the one egress the estate audits. Callers pass the private address space (scripts/tfhygiene/backend.py RFC1918_CIDRS), never a literal. REJECT and not DROP, deliberately: the plan's word is `drops` and the target is a refusal, because the failure this produces is a client whose proxy settings are wrong, and a timeout is the one symptom nobody diagnoses correctly (the same reasoning that puts `http_access deny all` last in the proxy's own configuration - a fast, named refusal beats a hang)."
  type        = list(string)
  default     = []
}

variable "no_masquerade_cidrs" {
  description = "Destination ranges that must see the client's tunnel address instead of this host's - empty by default. Every other destination is masqueraded to this instance, exactly as before. The one caller and the one reason: the proxy's access log is the estate's egress evidence (Stage 11), and a log in which every line reads `the VPN host` identifies nothing. Passing the hub's public subnet ranges - where the proxy lives - gives Squid a per-device source with no logging change anywhere. Why destinations and not `the whole VPC`, which is the tidy-looking version and is wrong: the VPC resolver at `.2` sits inside the VPC too, and the Amazon DNS server answers requests from within the VPC's own range - a tunnel packet arriving with a `10.90.0.x` source is not that, so exempting the VPC CIDR would take the tunnel's DNS down and the symptom would look like anything but a masquerade rule. The public subnets are the narrow, correct answer. What it costs: source/destination checking on this ENI, which main.tf keys off this list being non-empty - a packet that leaves with a foreign source and returns to a foreign destination is dropped by the ENI before any kernel rule sees it. It also needs a route: the peer range pointed at this host's ENI in the route table of whatever subnet the far end sits in, and that route is the caller's (6c step 4.7)."
  type        = list(string)
  default     = []
}

variable "mtu" {
  description = "The tunnel's MTU on the server side, and it governs one direction only: the size of what this host injects into the tunnel, which is the download direction for every client. Absent this line wg-quick derives it from the uplink - 9001 on an AWS ENA, so wg0 came up at 8921 (measured 2026-08-17), a value nobody chose and which no internet path carries. Why 1280 and not a larger 'correct' value: it is the IPv6 minimum and the same number the client template pins, so the two sides of the design say one thing. The reason this was left open at pass 2 - that a server value trades against every client's path at once, rather than one - only bites when the value chosen sits between paths; the floor trades against nobody. What it does not fix: the upload direction is still governed by the client's own MTU line, typed by hand per device, and closing that needs an MSS clamp in PostUp - deliberately not here, because a clamp is two rules whose directions are easy to get wrong by reading and which nothing in this repository would exercise (Lesson 20)."
  type        = number
  default     = 1280

  validation {
    # 1280 is the IPv6 minimum link MTU and the floor a WireGuard interface may carry; 8921 is
    # what the uplink offered. A value outside that band is a typo rather than a decision, and
    # the failure it would otherwise produce is the silent one: a tunnel that handshakes, passes
    # DNS, and stalls on anything large (docs/plan/runbooks/vpn.md section C4).
    condition     = var.mtu >= 1280 && var.mtu <= 8921
    error_message = "mtu must be between 1280 (the IPv6 minimum, and this design's choice) and 8921 (what an AWS ENA's 9001 leaves after WireGuard's 80 bytes)."
  }
}

variable "listen_port" {
  description = "The UDP port the tunnel listens on - and the only world-open port in this estate (step 3.1). It must match the ingress rule of the [P] security group the caller passes, where production/networking/ writes 51820 as a literal."
  type        = number
  default     = 51820
}

variable "log_retention_days" {
  description = "Retention of the handshake log group, 30 days - the same decision Stage 3 took for flow logs, for the same reason: a diagnostic, not an audit trail."
  type        = number
  default     = 30
}

variable "alarm_actions" {
  description = "The SNS topic ARNs the health alarm notifies when the running host fails its status checks - the caller's account alerts topic (Stage 12 step 2.2). Empty, the default, leaves the alarm notifying nobody. The topic's policy must admit cloudwatch.amazonaws.com for this account's alarms, which ./aws/observability.py OB-3 reads."
  type        = list(string)
  default     = []
}

variable "root_volume_size" {
  description = "GiB. The [D] idle cost of this host, ~USD 0.65/month at gp3 rates (docs/PRICING.md 3) - it goes on billing while the instance is stopped, which is the deal [D] makes."
  type        = number
  default     = 8
}
