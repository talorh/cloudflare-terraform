# Enterprise: one set of rules for many zones.
resource "cloudflare_ruleset" "baseline" {
  account_id  = var.account_id
  name        = "Security baseline"
  description = "Rules that apply to every production zone."
  kind        = "custom"
  phase       = "http_request_firewall_custom"

  rules = [{
    ref         = "block_hidden_files"
    description = "Block requests for hidden files"
    expression  = "(http.request.uri.path contains \"/.git/\") or (http.request.uri.path contains \"/.env\")"
    action      = "block"
  }]
}

locals {
  zones = join(" ", [for domain in sort(tolist(var.production_domains)) : format("%q", domain)])
}

# A ruleset does nothing until this entry point runs it. An account has one entry point for each phase.
resource "cloudflare_ruleset" "custom_entry_point" {
  account_id  = var.account_id
  name        = "Account custom rules"
  description = "Runs the baseline on production zones."
  kind        = "root"
  phase       = "http_request_firewall_custom"

  rules = [{
    ref               = "run_baseline"
    description       = "Run the security baseline"
    expression        = "(cf.zone.name in {${local.zones}}) and (cf.zone.plan eq \"ENT\")"
    action            = "execute"
    action_parameters = { id = cloudflare_ruleset.baseline.id }
  }]
}

resource "cloudflare_ruleset" "managed_entry_point" {
  account_id  = var.account_id
  name        = "Account managed rules"
  description = "Runs the Cloudflare managed ruleset on production zones."
  kind        = "root"
  phase       = "http_request_firewall_managed"

  rules = [{
    ref         = "run_cloudflare_managed"
    description = "Run the Cloudflare managed ruleset"
    expression  = "(cf.zone.name in {${local.zones}}) and (cf.zone.plan eq \"ENT\")"
    action      = "execute"
    action_parameters = {
      id        = "efb7b8c949ac4650a09736fc376e9aee"
      overrides = { action = "log" }
    }
  }]
}
