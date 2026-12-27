# One of these exists in every account that uses Zero Trust. Import it before your first apply.
resource "cloudflare_zero_trust_organization" "this" {
  account_id                         = var.account_id
  name                               = "Example"
  auth_domain                        = var.team_domain
  session_duration                   = "12h"
  user_seat_expiration_inactive_time = "730h"
  is_ui_read_only                    = false

  custom_pages = {
    forbidden = cloudflare_zero_trust_access_custom_page.forbidden.id
  }

  lifecycle {
    prevent_destroy = true
  }
}

resource "cloudflare_zero_trust_access_custom_page" "forbidden" {
  account_id  = var.account_id
  name        = "forbidden"
  type        = "forbidden"
  custom_html = file("${path.module}/pages/forbidden.html")
}

resource "cloudflare_zero_trust_access_identity_provider" "entra" {
  account_id = var.account_id
  name       = "Microsoft Entra ID"
  type       = "azureAD"

  config = {
    client_id      = var.entra.client_id
    client_secret  = var.entra_client_secret
    directory_id   = var.entra.directory_id
    support_groups = true
  }

  scim_config = {
    enabled                  = true
    user_deprovision         = true
    seat_deprovision         = true
    identity_update_behavior = "automatic"
  }
}

resource "cloudflare_zero_trust_access_key_configuration" "this" {
  account_id                 = var.account_id
  key_rotation_interval_days = 90
}
