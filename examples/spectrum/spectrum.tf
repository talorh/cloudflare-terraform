# Puts DDoS protection in front of a service that isn't a website.
resource "cloudflare_spectrum_application" "sftp" {
  zone_id            = var.zone_id
  protocol           = "tcp/22"
  traffic_type       = "direct"
  origin_direct      = [var.sftp_origin]
  ip_firewall        = true
  proxy_protocol     = "off"
  tls                = "off"
  argo_smart_routing = false

  dns = {
    name = "sftp.${var.domain}"
    type = "CNAME"
  }

  edge_ips = {
    type         = "dynamic"
    connectivity = "all"
  }
}
