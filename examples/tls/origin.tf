# A certificate for your origin that only Cloudflare trusts.
resource "cloudflare_origin_ca_certificate" "this" {
  zone_id = var.zone_id
  csr     = var.origin_csr
  # Keep the wildcard first. Cloudflare returns the names in that order, and a new order means a new certificate.
  hostnames          = ["*.${var.domain}", var.domain]
  request_type       = "origin-ecc"
  requested_validity = 365

  lifecycle {
    create_before_destroy = true
  }
}

# Lets Full (strict) mode trust origins that use your private CA.
resource "cloudflare_custom_origin_trust_store" "private_ca" {
  zone_id     = var.zone_id
  certificate = var.origin_ca_certificate
}

# Makes Cloudflare offer your origin post-quantum key exchange and nothing else. An origin that can't do it answers
# with error 525, so test yours first. The README says how. Add "fips" to keep to FIPS-approved groups as well.
resource "cloudflare_origin_tls_compliance_modes" "this" {
  zone_id = var.zone_id
  value   = ["pqh"]
}

# Tests what your origins support, and sends that key share first.
resource "cloudflare_zone_auto_origin_tls_kex" "this" {
  zone_id = var.zone_id
  enabled = true
}
