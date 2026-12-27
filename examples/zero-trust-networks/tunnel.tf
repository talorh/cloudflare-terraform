# Run cloudflared on two or more servers with the same token, so one can restart without an outage.
resource "cloudflare_zero_trust_tunnel_cloudflared" "sydney" {
  account_id = var.account_id
  name       = "sydney"
  config_src = "cloudflare"
}

resource "cloudflare_zero_trust_tunnel_cloudflared_config" "sydney" {
  account_id = var.account_id
  tunnel_id  = cloudflare_zero_trust_tunnel_cloudflared.sydney.id

  config = {
    ingress = [
      {
        hostname = "intranet.${var.domain}"
        service  = "https://intranet.internal.example:443"
      },
      # The last rule has to match everything.
      { service = "http_status:404" },
    ]
  }
}

resource "cloudflare_dns_record" "intranet" {
  zone_id = var.zone_id
  name    = "intranet.${var.domain}"
  type    = "CNAME"
  content = "${cloudflare_zero_trust_tunnel_cloudflared.sydney.id}.cfargotunnel.com"
  proxied = true
  ttl     = 1
}
