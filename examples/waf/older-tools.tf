# These still work, but custom rules can do the same job in one place. Use them when you adopt an account
# that already has them.

resource "cloudflare_access_rule" "blocked_network" {
  zone_id = var.zone_id
  mode    = "block"
  notes   = "Abuse reported by the security team"

  configuration = {
    target = "ip_range"
    value  = "198.51.100.0/24"
  }
}

resource "cloudflare_zone_lockdown" "staging" {
  zone_id        = var.zone_id
  description    = "Only the office can reach staging"
  urls           = ["staging.${var.domain}/*"]
  configurations = [for range in var.office_ranges : { target = "ip_range", value = range }]
}

resource "cloudflare_user_agent_blocking_rule" "old_scanner" {
  zone_id     = var.zone_id
  description = "Block an old scanner"
  mode        = "block"

  configuration = {
    target = "ua"
    value  = "ExampleScanner/1.0"
  }
}
