# Cloudflare Mesh node (WARP Connector): joins a whole network both ways.
resource "cloudflare_zero_trust_tunnel_warp_connector" "branch" {
  account_id = var.account_id
  name       = "branch"
  ha         = true
}

resource "cloudflare_zero_trust_tunnel_warp_connector_config" "branch" {
  account_id = var.account_id
  tunnel_id  = cloudflare_zero_trust_tunnel_warp_connector.branch.id
  ha_mode    = "local"

  config = {
    vips = [{ address = "10.20.0.2" }]
  }
}

resource "cloudflare_zero_trust_tunnel_cloudflared_route" "branch" {
  account_id = var.account_id
  tunnel_id  = cloudflare_zero_trust_tunnel_warp_connector.branch.id
  network    = "10.20.0.0/24"
  comment    = "Branch office"
}
