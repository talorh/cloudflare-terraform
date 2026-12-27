# Virtual networks let two sites use the same private range.
resource "cloudflare_zero_trust_tunnel_cloudflared_virtual_network" "production" {
  account_id         = var.account_id
  name               = "production"
  comment            = "Production data centres"
  is_default_network = false
}

resource "cloudflare_zero_trust_tunnel_cloudflared_route" "sydney" {
  account_id         = var.account_id
  tunnel_id          = cloudflare_zero_trust_tunnel_cloudflared.sydney.id
  virtual_network_id = cloudflare_zero_trust_tunnel_cloudflared_virtual_network.production.id
  network            = var.private_network
  comment            = "Sydney data centre"
}

resource "cloudflare_zero_trust_network_hostname_route" "ledger" {
  account_id = var.account_id
  tunnel_id  = cloudflare_zero_trust_tunnel_cloudflared.sydney.id
  hostname   = "ledger.internal.example"
  comment    = "Ledger application"
}
