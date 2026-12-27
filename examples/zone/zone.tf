resource "cloudflare_zone" "this" {
  account = { id = var.account_id }
  name    = var.domain
  type    = "full"

  lifecycle {
    prevent_destroy = true
  }
}

# Stops anyone adding this domain to another Cloudflare account.
resource "cloudflare_zone_hold" "this" {
  zone_id            = cloudflare_zone.this.id
  include_subdomains = true
}

resource "cloudflare_zone_setting" "this" {
  for_each = var.zone_settings

  zone_id    = cloudflare_zone.this.id
  setting_id = each.key
  value      = each.value
}

# HSTS tells browsers to use HTTPS only. Start with a short max_age, as browsers remember it.
resource "cloudflare_zone_setting" "hsts" {
  zone_id    = cloudflare_zone.this.id
  setting_id = "security_header"
  value = {
    strict_transport_security = {
      enabled            = true
      max_age            = 86400
      include_subdomains = false
      preload            = false
      nosniff            = true
    }
  }
}

resource "cloudflare_security_txt" "this" {
  zone_id             = cloudflare_zone.this.id
  enabled             = true
  contact             = [var.security_contact]
  expires             = "2027-12-01T00:00:00Z"
  preferred_languages = "en"
}
