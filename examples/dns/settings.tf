# After the first apply, add the DS record from the outputs at your registrar.
resource "cloudflare_zone_dnssec" "this" {
  zone_id = var.zone_id
  status  = "active"
}

# Can't be imported. Copy the current values here first, or the first apply will change them.
resource "cloudflare_zone_dns_settings" "this" {
  zone_id             = var.zone_id
  flatten_all_cnames  = false
  multi_provider      = false
  ns_ttl              = 86400
  secondary_overrides = false
  zone_mode           = "standard"
}

# What each new zone in the account starts with.
resource "cloudflare_account_dns_settings" "this" {
  account_id = var.account_id

  zone_defaults = {
    flatten_all_cnames = false
    multi_provider     = false
    zone_mode          = "standard"
  }
}

# Internal DNS (Enterprise): a view is the set of zones that a Gateway resolver policy can answer from.
resource "cloudflare_account_dns_settings_internal_view" "corporate" {
  account_id = var.account_id
  name       = "corporate"
  zones      = [var.zone_id]
}
