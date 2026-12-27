resource "cloudflare_zero_trust_access_mtls_certificate" "devices" {
  account_id           = var.account_id
  name                 = "Device CA"
  certificate          = var.client_ca_certificate
  associated_hostnames = ["partners.${var.domain}"]
}

# This holds the settings of every mTLS hostname in the account, so manage it in one place only.
resource "cloudflare_zero_trust_access_mtls_hostname_settings" "this" {
  account_id = var.account_id

  settings = [{
    hostname                      = "partners.${var.domain}"
    china_network                 = false
    client_certificate_forwarding = true
  }]

  # The hostname has to be on the certificate first.
  depends_on = [cloudflare_zero_trust_access_mtls_certificate.devices]
}
