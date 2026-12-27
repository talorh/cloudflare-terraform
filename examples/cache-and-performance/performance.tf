# Argo Smart Routing. Billed by use.
resource "cloudflare_argo_smart_routing" "this" {
  zone_id = var.zone_id
  value   = "on"
}

resource "cloudflare_observatory_scheduled_test" "home_page" {
  zone_id   = var.zone_id
  url       = "${var.domain}/"
  region    = "australia-southeast1"
  frequency = "WEEKLY"
}

resource "cloudflare_web_analytics_site" "this" {
  account_id   = var.account_id
  zone_tag     = var.zone_id
  auto_install = true
}

resource "cloudflare_web_analytics_rule" "skip_private_pages" {
  account_id = var.account_id
  ruleset_id = cloudflare_web_analytics_site.this.ruleset.id
  host       = var.domain
  paths      = ["/account/*"]
  inclusive  = false
}

# Serves Google tags from your own domain.
resource "cloudflare_google_tag_gateway" "this" {
  zone_id        = var.zone_id
  enabled        = true
  endpoint       = "/metrics"
  measurement_id = var.google_tag_id
  set_up_tag     = false
}
