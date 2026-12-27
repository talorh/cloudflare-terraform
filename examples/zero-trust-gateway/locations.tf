resource "cloudflare_zero_trust_dns_location" "office" {
  account_id     = var.account_id
  name           = "Sydney office"
  client_default = false
  ecs_support    = false

  endpoints = {
    doh  = { enabled = true, require_token = false }
    dot  = { enabled = false }
    ipv4 = { enabled = true }
    ipv6 = { enabled = false }
  }

  networks = [{ network = var.office_network }]
}

# For devices that can't run the Cloudflare One Client.
resource "cloudflare_zero_trust_gateway_proxy_endpoint" "office" {
  account_id = var.account_id
  name       = "Sydney office"
  kind       = "ip"
  ips        = var.office_proxy_ips
}

resource "cloudflare_zero_trust_gateway_pacfile" "office" {
  account_id  = var.account_id
  name        = "Office browsers"
  description = "Sends browser traffic to the proxy endpoint"
  slug        = "office"

  contents = templatefile("${path.module}/proxy.pac.tftpl", {
    proxy_host = "${cloudflare_zero_trust_gateway_proxy_endpoint.office.subdomain}.proxy.cloudflare-gateway.com"
  })
}
