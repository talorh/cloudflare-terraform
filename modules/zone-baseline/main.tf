resource "cloudflare_zone" "this" {
  account = { id = var.account_id }
  name    = var.domain
  type    = "full"

  lifecycle {
    prevent_destroy = true
  }
}

resource "cloudflare_zone_hold" "this" {
  count = var.zone_hold ? 1 : 0

  zone_id            = cloudflare_zone.this.id
  include_subdomains = true
}

# Signs DNS answers. If your registrar isn't Cloudflare, add the DS record from the outputs there.
resource "cloudflare_zone_dnssec" "this" {
  zone_id = cloudflare_zone.this.id
  status  = "active"
}

locals {
  settings = merge({
    ssl                      = "strict"
    always_use_https         = "on"
    min_tls_version          = "1.2"
    tls_1_3                  = "on"
    automatic_https_rewrites = "on"
  }, var.settings)
}

resource "cloudflare_zone_setting" "this" {
  for_each = local.settings

  zone_id    = cloudflare_zone.this.id
  setting_id = each.key
  value      = each.value
}

resource "cloudflare_zone_setting" "hsts" {
  zone_id    = cloudflare_zone.this.id
  setting_id = "security_header"
  value = {
    strict_transport_security = {
      enabled            = var.hsts_max_age > 0
      max_age            = var.hsts_max_age
      include_subdomains = false
      preload            = false
      nosniff            = true
    }
  }
}

# Post-quantum key exchange with your web server. Cloudflare tests what the server supports, and uses it.
resource "cloudflare_zone_auto_origin_tls_kex" "this" {
  zone_id = cloudflare_zone.this.id
  enabled = true

  # It needs a TLS mode that encrypts the link to your web server, so the settings go first.
  depends_on = [cloudflare_zone_setting.this]
}

# With "require", Cloudflare offers the web server nothing else. A server that can't do it answers with error 525.
resource "cloudflare_origin_tls_compliance_modes" "this" {
  zone_id = cloudflare_zone.this.id
  value   = var.post_quantum_origin == "require" ? ["pqh"] : []
}

# Adds a field to each sign-in request that says whether its password has leaked. Your own rules can then use it.
resource "cloudflare_leaked_credential_check" "this" {
  zone_id = cloudflare_zone.this.id
  enabled = true
}

locals {
  # IDs of the rulesets Cloudflare maintains. They are the same in every account.
  managed_rulesets = {
    cloudflare_managed = { id = "efb7b8c949ac4650a09736fc376e9aee", description = "Cloudflare managed ruleset" }
    owasp_core         = { id = "4814384a9e5d4991b9815dcfc25d2f1f", description = "OWASP core ruleset" }
  }
}

resource "cloudflare_ruleset" "managed" {
  count = var.managed_rules == "off" ? 0 : 1

  zone_id     = cloudflare_zone.this.id
  name        = "Managed rules"
  description = "Cloudflare and OWASP managed rules."
  kind        = "zone"
  phase       = "http_request_firewall_managed"

  rules = [for ref in ["cloudflare_managed", "owasp_core"] : {
    ref         = ref
    description = local.managed_rulesets[ref].description
    expression  = "true"
    action      = "execute"
    action_parameters = {
      id = local.managed_rulesets[ref].id
      # Null keeps the action Cloudflare recommends for each rule.
      overrides = var.managed_rules == "log" ? { action = "log" } : null
    }
  }]
}

resource "cloudflare_dns_record" "this" {
  for_each = var.records

  zone_id  = cloudflare_zone.this.id
  name     = each.value.name
  type     = each.value.type
  content  = each.value.content
  proxied  = each.value.proxied
  ttl      = each.value.ttl
  priority = each.value.priority
  comment  = each.value.comment
}
