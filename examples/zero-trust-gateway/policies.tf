resource "cloudflare_zero_trust_list" "blocked_domains" {
  account_id  = var.account_id
  name        = "Blocked domains"
  description = "Domains nobody may visit"
  type        = "DOMAIN"
  items       = [for domain in var.blocked_domains : { value = domain }]
}

locals {
  # An expression names a list as a dollar sign and then the list ID.
  blocked_domains = format("$%s", cloudflare_zero_trust_list.blocked_domains.id)
}

# Rules run in order of precedence, lowest first, and no two can share a number. Rules made in the dashboard use 1000, 2000
# and so on, so these sit between them. Leave gaps so you can add a rule between two others.
resource "cloudflare_zero_trust_gateway_policy" "block_threats" {
  account_id  = var.account_id
  name        = "Block security threats"
  description = "Malware, phishing, command and control, and other security categories"
  precedence  = 500
  enabled     = true
  action      = "block"
  filters     = ["dns"]
  traffic     = "any(dns.security_category[*] in {68 80 83 117 131 134 151 153 175 176 178 187 188 191})"

  rule_settings = {
    block_page_enabled = true
    block_reason       = "This site is a security risk"
  }
}

resource "cloudflare_zero_trust_gateway_policy" "block_domains" {
  account_id  = var.account_id
  name        = "Block listed domains"
  description = "Domains on our own list"
  precedence  = 1500
  enabled     = true
  action      = "block"
  filters     = ["dns"]
  traffic     = "any(domains[*] in ${local.blocked_domains})"
}

resource "cloudflare_zero_trust_gateway_policy" "database_access" {
  account_id  = var.account_id
  name        = "Only finance reaches the ledger"
  description = "Blocks everyone else from the ledger database"
  precedence  = 2500
  enabled     = true
  action      = "block"
  filters     = ["l4"]
  traffic     = "ip.dst in {10.10.0.0/24} and net.dst.port in {5432}"
  identity    = "not(any(identity.groups.name[*] in {\"Finance\"}))"
}

resource "cloudflare_zero_trust_gateway_policy" "isolate_unknown_sites" {
  account_id  = var.account_id
  name        = "Isolate new domains"
  description = "Opens new domains in a remote browser and stops people pasting into them"
  precedence  = 3500
  enabled     = true
  action      = "isolate"
  filters     = ["http"]
  traffic     = "any(security_categories[*] in {169 177})"

  rule_settings = {
    biso_admin_controls = {
      version  = "v2"
      copy     = "enabled"
      paste    = "disabled"
      download = "disabled"
      upload   = "disabled"
      keyboard = "enabled"
      printing = "disabled"
    }
  }
}
