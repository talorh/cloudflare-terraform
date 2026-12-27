# Checks prompts sent to your own AI apps.
resource "cloudflare_ai_security" "this" {
  zone_id = var.zone_id
  enabled = true
}

resource "cloudflare_ai_security_custom_topics" "this" {
  zone_id = var.zone_id

  topics = [{
    label = "legal-advice"
    topic = "legal advice about a person's own situation"
  }]

  # The API refuses topics until AI security is on.
  depends_on = [cloudflare_ai_security.this]
}

# Asks AI agents to pay for each call to a paid API.
resource "cloudflare_monetization_rules" "this" {
  zone_id = var.zone_id

  rules = [{
    description = "Market data for AI agents"
    expression  = "starts_with(http.request.uri.path, \"/paid/\")"
    scheme      = "exact"
    price       = "10000"
    address     = var.wallet_address
    enabled     = true
  }]
}
