resource "cloudflare_token_validation_config" "identity_provider" {
  zone_id       = var.zone_id
  title         = "Identity provider"
  description   = "Tokens issued by the corporate identity provider."
  token_type    = "JWT"
  token_sources = ["http.request.headers[\"authorization\"][0]"]

  credentials = {
    keys = [{
      alg = "RS256"
      kty = "RSA"
      kid = var.jwt_public_key.kid
      n   = var.jwt_public_key.n
      e   = var.jwt_public_key.e
    }]
  }
}

resource "cloudflare_token_validation_rules" "api" {
  zone_id     = var.zone_id
  title       = "Valid token on the API"
  description = "Every call to the API needs a valid token."
  action      = var.require_valid_jwt ? "block" : "log"
  enabled     = true
  expression  = "is_jwt_valid(\"${cloudflare_token_validation_config.identity_provider.id}\")"

  selector = {
    include = [{ host = ["api.${var.domain}"] }]
  }
}
