# Your own firewall rules. Keep each ref the same for the life of the rule.
resource "cloudflare_ruleset" "custom" {
  zone_id     = module.zone.zone_id
  name        = "Custom rules"
  description = "Rules written for this website."
  kind        = "zone"
  phase       = "http_request_firewall_custom"

  rules = [{
    ref         = "block_hidden_files"
    description = "Block requests for files such as .env and .git"
    expression  = "(http.request.uri.path contains \"/.env\") or (http.request.uri.path contains \"/.git/\")"
    action      = "block"
  }]
}
