# Tidies up odd-looking URLs before your rules see them, so they can't be used to slip past a rule.
resource "cloudflare_url_normalization_settings" "this" {
  zone_id = cloudflare_zone.this.id
  type    = "cloudflare"
  scope   = "incoming"
}

resource "cloudflare_managed_transforms" "this" {
  zone_id = cloudflare_zone.this.id

  managed_request_headers = [
    { id = "add_visitor_location_headers", enabled = true },
  ]

  managed_response_headers = [
    { id = "remove_x-powered-by_header", enabled = true },
    { id = "add_security_headers", enabled = true },
  ]
}

resource "cloudflare_nel_setting" "this" {
  zone_id = cloudflare_zone.this.id
  value   = { enabled = true }
}
