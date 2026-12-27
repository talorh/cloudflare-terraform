resource "cloudflare_r2_bucket" "knowledge" {
  account_id = var.account_id
  name       = "knowledge-base"

  lifecycle {
    prevent_destroy = true
  }
}

resource "cloudflare_ai_search_token" "this" {
  account_id = var.account_id
  name       = "knowledge-base"
  cf_api_id  = var.ai_search_api_key_id
  cf_api_key = var.ai_search_api_key
}

resource "cloudflare_ai_search_namespace" "support" {
  account_id  = var.account_id
  name        = "support"
  description = "Search for the support team"
}

resource "cloudflare_ai_search_instance" "knowledge" {
  account_id    = var.account_id
  id            = "knowledge-base"
  namespace     = cloudflare_ai_search_namespace.support.name
  type          = "r2"
  source        = cloudflare_r2_bucket.knowledge.name
  token_id      = cloudflare_ai_search_token.this.id
  ai_gateway_id = cloudflare_ai_gateway.this.id
}
