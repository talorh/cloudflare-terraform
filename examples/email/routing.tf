# Adds the MX and SPF records. If the domain already receives mail elsewhere, this moves it to Cloudflare.
resource "cloudflare_email_routing_dns" "this" {
  zone_id = var.zone_id
  name    = var.domain
}

resource "cloudflare_email_routing_settings" "this" {
  zone_id            = var.zone_id
  support_subaddress = true
}

resource "cloudflare_email_routing_address" "team" {
  account_id = var.account_id
  email      = var.team_inbox
}

resource "cloudflare_email_routing_rule" "hello" {
  zone_id  = var.zone_id
  name     = "hello"
  enabled  = true
  priority = 10

  matchers = [{ type = "literal", field = "to", value = "hello@${var.domain}" }]
  actions  = [{ type = "forward", value = [cloudflare_email_routing_address.team.email] }]
}

resource "cloudflare_email_routing_catch_all" "drop" {
  zone_id  = var.zone_id
  name     = "drop everything else"
  enabled  = true
  matchers = [{ type = "all" }]
  actions  = [{ type = "drop" }]
}
