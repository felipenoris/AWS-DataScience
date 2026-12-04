# vpn-anchors.tf - what is left of Stage 4's [P] VPN anchors: a `removed` block for the Elastic IP.
#
# The tunnel runs in Production's VPC-Networking since 6c pass 4 (D38). The Elastic IP was
# transferred between accounts - the address kept its value and arrived under a new allocation id,
# imported into production/networking/ at 6c step 4.6 - so the object this slice created is not this
# account's. `destroy = false` forgets it here and never releases it; a release would take the
# tunnel's endpoint away from every enrolled device.
#
# The other anchors, the security group and the host-key secret container, were destroyed at 6c
# step 6.5.
removed {
  from = aws_eip.wireguard

  lifecycle {
    destroy = false
  }
}
