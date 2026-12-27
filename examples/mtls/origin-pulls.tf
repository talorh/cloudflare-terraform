# Authenticated origin pulls: Cloudflare proves who it is to your origin.
resource "cloudflare_authenticated_origin_pulls_certificate" "zone" {
  zone_id     = var.zone_id
  certificate = var.origin_pull_certificate
  private_key = var.origin_pull_private_key
}

resource "cloudflare_authenticated_origin_pulls_settings" "zone" {
  zone_id = var.zone_id
  enabled = true

  # The setting has no reference to the certificate, so the order has to be stated.
  depends_on = [cloudflare_authenticated_origin_pulls_certificate.zone]
}

# A different certificate for one hostname.
resource "cloudflare_authenticated_origin_pulls_hostname_certificate" "payments" {
  zone_id     = var.zone_id
  certificate = var.origin_pull_certificate
  private_key = var.origin_pull_private_key
}

resource "cloudflare_authenticated_origin_pulls" "payments" {
  zone_id = var.zone_id

  config = [{
    hostname = "payments.${var.domain}"
    cert_id  = cloudflare_authenticated_origin_pulls_hostname_certificate.payments.id
    enabled  = true
  }]
}
