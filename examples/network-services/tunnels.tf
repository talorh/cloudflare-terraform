resource "cloudflare_magic_wan_bgp_filter_profile" "from_sydney" {
  account_id   = var.account_id
  name         = "sydney-import"
  description  = "Prefixes Sydney may announce"
  match_action = "allow"
  targets      = ["10.10.0.0/16"]
}

resource "cloudflare_magic_wan_ipsec_tunnel" "sydney" {
  account_id          = var.account_id
  name                = "syd-ipsec-1"
  description         = "Sydney data centre"
  cloudflare_endpoint = var.cloudflare_endpoint
  customer_endpoint   = var.customer_endpoint
  interface_address   = "10.255.0.0/31"
  psk                 = var.ipsec_psk
  replay_protection   = true

  bgp = {
    customer_asn     = var.customer_asn
    import_filter_id = cloudflare_magic_wan_bgp_filter_profile.from_sydney.id
  }

  health_check = {
    enabled   = true
    type      = "request"
    direction = "bidirectional"
    rate      = "mid"
  }
}

resource "cloudflare_magic_wan_gre_tunnel" "sydney" {
  account_id              = var.account_id
  name                    = "syd-gre-1"
  description             = "Sydney data centre"
  cloudflare_gre_endpoint = var.cloudflare_endpoint
  customer_gre_endpoint   = var.customer_endpoint
  interface_address       = "10.255.0.2/31"
  mtu                     = 1476
  ttl                     = 64

  health_check = {
    enabled   = true
    type      = "reply"
    direction = "unidirectional"
    rate      = "mid"
  }
}

locals {
  # The next hop is the router's side of the tunnel's /31.
  next_hop = cidrhost(
    var.on_ramp_type == "ipsec" ? cloudflare_magic_wan_ipsec_tunnel.sydney.interface_address : cloudflare_magic_wan_gre_tunnel.sydney.interface_address,
    1,
  )
}

resource "cloudflare_magic_wan_static_route" "protected_prefix" {
  account_id  = var.account_id
  description = "Send the protected prefix to Sydney"
  prefix      = var.protected_prefix
  nexthop     = local.next_hop
  priority    = 100
}
