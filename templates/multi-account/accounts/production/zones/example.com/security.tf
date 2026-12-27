# Owned by the security team: the firewall rules and rate limits. Keep each ref the same for the life of the rule.
locals {
  country_rule = {
    ref         = "blocked_countries"
    description = "Block countries we don't serve"
    expression  = "ip.src.country in {${join(" ", formatlist("\"%s\"", sort(var.blocked_countries)))}}"
    action      = "block"
  }
}

resource "cloudflare_ruleset" "custom" {
  zone_id     = module.zone.zone_id
  name        = "Custom rules"
  description = "Rules written for this zone."
  kind        = "zone"
  phase       = "http_request_firewall_custom"

  rules = concat(length(var.blocked_countries) > 0 ? [local.country_rule] : [], [
    {
      ref         = "attack_score"
      description = "Block requests that look like an attack"
      expression  = "cf.waf.score le 20"
      action      = "block"
    },
    {
      ref         = "leaked_passwords"
      description = "Challenge sign-ins that use a leaked username and password"
      expression  = "cf.waf.credential_check.username_and_password_leaked"
      action      = "managed_challenge"
    },
  ])
}

resource "cloudflare_ruleset" "rate_limits" {
  zone_id     = module.zone.zone_id
  name        = "Rate limits"
  description = "Limits for sensitive endpoints."
  kind        = "zone"
  phase       = "http_ratelimit"

  rules = [{
    ref         = "sign_in"
    description = "Ten sign-in attempts a minute for each address"
    expression  = "(http.request.uri.path eq \"/login\") and (http.request.method eq \"POST\")"
    action      = "block"
    ratelimit = {
      characteristics     = ["cf.colo.id", "ip.src"]
      period              = 60
      requests_per_period = 10
      mitigation_timeout  = 600
    }
  }]
}
