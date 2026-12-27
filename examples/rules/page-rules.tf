# Page Rules are the older way to do all of the above. Account API tokens can't manage them, so use a user
# token. For anything new, use the rule types in the other files.
resource "cloudflare_page_rule" "legacy" {
  zone_id  = var.zone_id
  target   = "${var.domain}/legacy/*"
  priority = 1
  status   = "active"

  actions = {
    cache_level = "bypass"
  }
}
