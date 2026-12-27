resource "cloudflare_zero_trust_access_tag" "internal" {
  account_id = var.account_id
  name       = "internal"
}

resource "cloudflare_zero_trust_access_application" "intranet" {
  account_id                 = var.account_id
  name                       = "Intranet"
  type                       = "self_hosted"
  session_duration           = "12h"
  allowed_idps               = [cloudflare_zero_trust_access_identity_provider.entra.id]
  auto_redirect_to_identity  = true
  http_only_cookie_attribute = true
  tags                       = [cloudflare_zero_trust_access_tag.internal.name]

  destinations = [{ type = "public", uri = "intranet.${var.domain}" }]

  policies = [
    { id = cloudflare_zero_trust_access_policy.staff.id, precedence = 1 },
    { id = cloudflare_zero_trust_access_policy.deployments.id, precedence = 2 },
  ]
}

# Signs people in to a SaaS app through Cloudflare.
resource "cloudflare_zero_trust_access_application" "crm" {
  account_id = var.account_id
  name       = "CRM"
  type       = "saas"
  policies   = [{ id = cloudflare_zero_trust_access_policy.staff.id, precedence = 1 }]

  saas_app = {
    auth_type            = "saml"
    sp_entity_id         = "https://crm.example.net"
    consumer_service_url = "https://crm.example.net/saml/acs"
    name_id_format       = "email"
  }
}

# Issues short-lived SSH certificates for an SSH app in the browser.
resource "cloudflare_zero_trust_access_application" "ssh" {
  account_id   = var.account_id
  name         = "Browser SSH"
  type         = "ssh"
  destinations = [{ type = "public", uri = "ssh.${var.domain}" }]
  policies     = [{ id = cloudflare_zero_trust_access_policy.staff.id, precedence = 1 }]
}

resource "cloudflare_zero_trust_access_short_lived_certificate" "ssh" {
  account_id = var.account_id
  app_id     = cloudflare_zero_trust_access_application.ssh.id
}
