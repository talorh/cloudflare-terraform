# Enterprise Bot Management. On Pro and Business use the sbfm_* settings, and on Free use fight_mode.
resource "cloudflare_bot_management" "this" {
  zone_id                = var.zone_id
  enable_js              = true
  auto_update_model      = true
  suppress_session_score = false
  ai_bots_protection     = "block"
  crawler_protection     = "enabled"
}

resource "cloudflare_ruleset" "bots" {
  zone_id     = var.zone_id
  name        = "Bot rules"
  description = "Uses the bot score to decide what to do."
  kind        = "zone"
  phase       = "http_request_firewall_custom"

  rules = [
    {
      ref         = "block_automated"
      description = "Block traffic that is almost certainly automated"
      expression  = "(cf.bot_management.score eq 1) and (not cf.bot_management.verified_bot)"
      action      = "block"
    },
    {
      ref         = "challenge_likely_automated"
      description = "Challenge traffic that is probably automated"
      expression  = "(cf.bot_management.score gt 1 and cf.bot_management.score lt 30) and (not cf.bot_management.verified_bot)"
      action      = "managed_challenge"
    },
  ]
}

# Checks a visitor through the whole session. Monitor records what it finds and changes nothing.
resource "cloudflare_precursor" "this" {
  zone_id           = var.zone_id
  mode              = "monitor"
  show_interstitial = false

  rules = [{
    description       = "Watch the sign-in page"
    expression        = "(http.request.uri.path eq \"/login\")"
    enabled           = true
    show_interstitial = false
  }]
}
