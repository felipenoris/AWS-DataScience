# Outputs - what other slices read through terraform_remote_state (never pasted).

output "vpc_id" {
  description = "This unit's VPC - the aws:SourceVpc anchor (step 3.3)."
  value       = module.vpc.vpc_id
}

output "vpc_cidr" {
  description = "The VPC CIDR."
  value       = module.vpc.vpc_cidr
}

output "s3_gateway_endpoint_id" {
  description = "The INT-05 anchor (step 3.2) - what Stage 5a's bucket policies condition on."
  value       = module.vpc.s3_gateway_endpoint_id
}

output "dynamodb_gateway_endpoint_id" {
  description = "The DynamoDB gateway endpoint id."
  value       = module.vpc.dynamodb_gateway_endpoint_id
}

output "public_subnet_ids" {
  description = "Public subnets by zone id - no host sits in them; the WireGuard host is the hub's (production/vpn/)."
  value       = module.vpc.public_subnet_ids
}

output "private_subnet_ids" {
  description = "Private subnets by zone id - Studio apps (Stage 6)."
  value       = module.vpc.private_subnet_ids
}

output "isolated_subnet_ids" {
  description = "Isolated subnets by zone id - empty on purpose (step 1.4)."
  value       = module.vpc.isolated_subnet_ids
}

output "public_route_table_id" {
  description = "Where step 6.3's tunnel route toward GitLab lands (pass 2)."
  value       = module.vpc.public_route_table_id
}

output "private_route_table_ids" {
  description = "Where the peering routes land (peerings.tf, and production/foundation/'s peers.tf); egress/ inserts no route (D38)."
  value       = module.vpc.private_route_table_ids
}

output "isolated_route_table_id" {
  description = "The isolated tier's route table."
  value       = module.vpc.isolated_route_table_id
}

output "endpoints_security_group_id" {
  description = "The endpoint SG (step 2.4) - egress/ attaches it to every interface endpoint."
  value       = module.vpc.endpoints_security_group_id
}

output "tier_security_group_ids" {
  description = "Baseline tier SGs."
  value       = module.vpc.tier_security_group_ids
}

# Not read by another slice: production/networking/ finds this zone by name and writes both halves
# of the association handshake, the authorization through its `sandbox` provider alias (6c step 2.5).
output "sandbox_awsds_internal_zone_id" {
  description = "sandbox.awsds.internal - associated with this VPC and with VPC-Networking (INT-22)."
  value       = aws_route53_zone.sandbox_awsds_internal.zone_id
}

# Stage 8 step 4.2 - the dev-env registration's deploy role (INT-18).
output "deploy_role_arn" {
  description = "awsds-deploy-devenv-sandbox - assumed only by the deploy runner's role; applies sandbox/dev-env/."
  value       = module.deploy_role.role_arn
}
