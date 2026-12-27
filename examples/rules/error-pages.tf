# Asset names may use only letters, numbers and underscores.
resource "cloudflare_custom_page_asset" "maintenance" {
  zone_id     = var.zone_id
  name        = "maintenance"
  description = "Shown when the origin is down"
  url         = "https://assets.${var.domain}/errors/maintenance.html"
}

resource "cloudflare_ruleset" "custom_errors" {
  zone_id     = var.zone_id
  name        = "Custom errors"
  description = "Friendlier error pages."
  kind        = "zone"
  phase       = "http_custom_errors"

  rules = [{
    ref         = "origin_down"
    description = "Show the maintenance page for origin errors"
    expression  = "(http.response.code ge 500)"
    action      = "serve_error"
    action_parameters = {
      asset_name   = cloudflare_custom_page_asset.maintenance.name
      content_type = "text/html"
      status_code  = 503
    }
  }]
}

resource "cloudflare_custom_pages" "waf_block" {
  zone_id    = var.zone_id
  identifier = "waf_block"
  state      = "customized"
  url        = "https://assets.${var.domain}/errors/blocked.html"
}
