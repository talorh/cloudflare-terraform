# Cloudflare makes and keeps the private key. You only take the CSR to your certificate authority.
resource "cloudflare_custom_csr" "this" {
  zone_id      = var.zone_id
  common_name  = var.domain
  organization = "Example Ltd"
  locality     = "Sydney"
  state        = "New South Wales"
  country      = "AU"
  key_type     = "p256v1"
  sans         = [var.domain, "www.${var.domain}"]
}

# With custom_csr_id there is no private_key argument, so no key ends up in state.
resource "cloudflare_custom_ssl" "this" {
  zone_id       = var.zone_id
  certificate   = var.custom_certificate
  custom_csr_id = cloudflare_custom_csr.this.id
  bundle_method = "ubiquitous"
  type          = "sni_custom"

  lifecycle {
    create_before_destroy = true
  }
}

# Keyless SSL: the private key never leaves your hardware security module.
resource "cloudflare_keyless_certificate" "hsm" {
  zone_id       = var.zone_id
  name          = "hsm-sydney"
  host          = "keyless.${var.domain}"
  port          = 2407
  certificate   = var.keyless_certificate
  bundle_method = "ubiquitous"
}
