resource "cloudflare_universal_ssl_setting" "this" {
  zone_id = var.zone_id
  enabled = true
}

# Issues a certificate for every proxied hostname, including deep subdomains.
resource "cloudflare_total_tls" "this" {
  zone_id               = var.zone_id
  enabled               = true
  certificate_authority = "google"
}

resource "cloudflare_certificate_pack" "advanced" {
  zone_id               = var.zone_id
  type                  = "advanced"
  certificate_authority = "google"
  validation_method     = "txt"
  validity_days         = 90
  hosts                 = [var.domain, "*.${var.domain}"]

  lifecycle {
    create_before_destroy = true
  }
}

# Tighter TLS for one hostname.
resource "cloudflare_hostname_tls_setting" "payments_minimum_version" {
  zone_id    = var.zone_id
  hostname   = "payments.${var.domain}"
  setting_id = "min_tls_version"
  value      = "1.3"
}

# Emails you when any authority issues a certificate for the domain.
resource "cloudflare_ct_alerting" "this" {
  zone_id = var.zone_id
  enabled = true
  emails  = [var.alert_email]
}
