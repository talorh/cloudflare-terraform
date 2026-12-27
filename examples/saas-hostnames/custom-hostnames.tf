resource "cloudflare_dns_record" "fallback_origin" {
  zone_id = var.zone_id
  name    = "origin.${var.domain}"
  type    = "A"
  content = "203.0.113.20"
  proxied = true
  ttl     = 1
}

resource "cloudflare_custom_hostname_fallback_origin" "this" {
  zone_id = var.zone_id
  origin  = cloudflare_dns_record.fallback_origin.name
}

# Lets your customers use their own domain with your service.
resource "cloudflare_custom_hostname" "customers" {
  for_each = var.customer_hostnames

  zone_id  = var.zone_id
  hostname = each.value

  ssl = {
    type                  = "dv"
    method                = "txt"
    certificate_authority = "google"
    settings = {
      min_tls_version = "1.2"
      tls_1_3         = "on" # Visitors only get post-quantum key exchange over TLS 1.3.
      http2           = "on"
    }
  }
}
