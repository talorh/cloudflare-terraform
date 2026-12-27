# Clients prove who they are to Cloudflare with a certificate from your own CA.
resource "cloudflare_mtls_certificate" "client_ca" {
  account_id   = var.account_id
  name         = "partner-api-ca"
  ca           = true
  certificates = var.client_ca_certificate
}

resource "cloudflare_certificate_authorities_hostname_associations" "client_ca" {
  zone_id             = var.zone_id
  mtls_certificate_id = cloudflare_mtls_certificate.client_ca.id
  hostnames           = ["partners.${var.domain}"]
}

# Or let Cloudflare's own CA sign the client certificate.
resource "cloudflare_client_certificate" "mobile_app" {
  zone_id       = var.zone_id
  csr           = var.client_csr
  validity_days = 365
}

# Asking for a certificate isn't enough. This rule turns away callers without a valid one.
resource "cloudflare_ruleset" "require_client_certificate" {
  zone_id     = var.zone_id
  name        = "Require client certificates"
  description = "Only callers with a valid certificate reach the partner API."
  kind        = "zone"
  phase       = "http_request_firewall_custom"

  rules = [{
    ref         = "require_partner_certificate"
    description = "Block partner API calls without a valid client certificate"
    expression  = "(http.host eq \"partners.${var.domain}\") and (not cf.tls_client_auth.cert_verified or cf.tls_client_auth.cert_revoked)"
    action      = "block"
  }]
}
