resource "cloudflare_ruleset" "custom" {
  zone_id     = var.zone_id
  name        = "Custom rules"
  description = "Rules written for this application."
  kind        = "zone"
  phase       = "http_request_firewall_custom"

  # Keep each ref the same for the life of the rule. Changing it replaces the rule and resets its history.
  rules = [
    {
      ref         = "admin_from_office_only"
      description = "Block the admin area from outside the office"
      expression  = "(http.request.uri.path wildcard \"/admin/*\") and (not ip.src in $office_networks)"
      action      = "block"
    },
    {
      ref         = "block_malicious_uploads"
      description = "Block uploads that contain malware"
      expression  = "cf.waf.content_scan.has_malicious_obj"
      action      = "block"
    },
    {
      ref         = "challenge_leaked_passwords"
      description = "Challenge sign-ins that use a leaked username and password"
      expression  = "(http.request.uri.path eq \"/login\") and (cf.waf.credential_check.username_and_password_leaked)"
      action      = "managed_challenge"
    },
    {
      ref         = "attack_score"
      description = "Block requests that look like an attack"
      expression  = "cf.waf.score le 20"
      action      = "block"
    },
    {
      # Old browsers and API clients can't do it yet, so this only logs. The log action needs an Enterprise plan.
      ref         = "sign_in_without_post_quantum"
      description = "Log sign-ins that didn't use post-quantum key exchange"
      expression  = "(http.request.uri.path eq \"/login\") and (cf.tls_client_key_exchange_group ne \"X25519MLKEM768\")"
      action      = "log"
    },
  ]

  # The rules name the list as text, so Terraform can't see that it has to exist first.
  depends_on = [cloudflare_list.office]
}

resource "cloudflare_ruleset" "rate_limits" {
  zone_id     = var.zone_id
  name        = "Rate limits"
  description = "Limits for sensitive endpoints."
  kind        = "zone"
  phase       = "http_ratelimit"

  rules = [{
    ref         = "login_attempts"
    description = "Five sign-in attempts a minute for each address"
    expression  = "(http.request.uri.path eq \"/login\") and (http.request.method eq \"POST\")"
    action      = "block"
    ratelimit = {
      characteristics     = ["cf.colo.id", "ip.src"]
      period              = 60
      requests_per_period = 5
      mitigation_timeout  = 600
    }
  }]
}

resource "cloudflare_ruleset" "http_ddos" {
  zone_id     = var.zone_id
  name        = "HTTP DDoS overrides"
  description = "Tunes the HTTP DDoS protection that is always on."
  kind        = "zone"
  phase       = "ddos_l7"

  rules = [{
    ref         = "http_ddos_override"
    description = "Keep the default sensitivity"
    expression  = "true"
    action      = "execute"
    action_parameters = {
      id        = "4d21379b4f9f4bb088e0729962c8b3cf"
      overrides = { sensitivity_level = "default" }
    }
  }]
}
