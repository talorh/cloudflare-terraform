# Network Flow: your routers send NetFlow or sFlow, and Cloudflare warns you about attacks.
resource "cloudflare_magic_network_monitoring_configuration" "this" {
  account_id       = var.account_id
  name             = "Network monitoring"
  default_sampling = 1000
  router_ips       = [var.customer_endpoint]
}

resource "cloudflare_magic_network_monitoring_rule" "volume" {
  account_id              = var.account_id
  name                    = "high-traffic"
  type                    = "threshold"
  prefixes                = [var.protected_prefix]
  bandwidth_threshold     = 1000000000
  duration                = "5m"
  automatic_advertisement = false

  # A rule needs somewhere to read traffic from.
  depends_on = [cloudflare_magic_network_monitoring_configuration.this]
}
