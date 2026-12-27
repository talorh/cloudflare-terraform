# IDs of the rulesets Cloudflare maintains. They are the same in every account.
locals {
  cloudflare_managed_ruleset = "efb7b8c949ac4650a09736fc376e9aee"
  owasp_core_ruleset         = "4814384a9e5d4991b9815dcfc25d2f1f"

  # Null keeps the action Cloudflare recommends for each rule.
  managed_action = var.managed_rules_action == "log" ? "log" : null
}

resource "cloudflare_ruleset" "managed" {
  zone_id     = var.zone_id
  name        = "Managed rules"
  description = "Cloudflare and OWASP managed rules."
  kind        = "zone"
  phase       = "http_request_firewall_managed"

  rules = [
    {
      ref         = "skip_health_checks"
      description = "Skip managed rules for health checks from the office"
      expression  = "(http.request.uri.path eq \"/healthz\") and (ip.src in $office_networks)"
      action      = "skip"
      action_parameters = {
        ruleset = "current"
      }
      logging = { enabled = true }
    },
    {
      ref         = "cloudflare_managed"
      description = "Cloudflare managed ruleset"
      expression  = "true"
      action      = "execute"
      action_parameters = {
        id           = local.cloudflare_managed_ruleset
        overrides    = local.managed_action == null ? null : { action = local.managed_action }
        matched_data = { public_key = var.payload_public_key }
      }
    },
    {
      ref         = "owasp_core"
      description = "OWASP core ruleset"
      expression  = "true"
      action      = "execute"
      action_parameters = {
        id        = local.owasp_core_ruleset
        overrides = local.managed_action == null ? null : { action = local.managed_action }
      }
    },
  ]

  # The skip rule names the list as text, so Terraform can't see that it has to exist first.
  depends_on = [cloudflare_list.office]
}

resource "cloudflare_waf_payload_logging_key" "zone" {
  zone_id    = var.zone_id
  public_key = var.payload_public_key
}
