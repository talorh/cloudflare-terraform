resource "cloudflare_leaked_credential_check" "this" {
  zone_id = var.zone_id
  enabled = true
}

# Tells the check where a custom login API keeps the username and password.
resource "cloudflare_leaked_credential_check_rule" "login_api" {
  zone_id  = var.zone_id
  username = "lookup_json_string(http.request.body.raw, \"user\")"
  password = "lookup_json_string(http.request.body.raw, \"secret\")"

  # The API refuses a rule until the check is on.
  depends_on = [cloudflare_leaked_credential_check.this]
}

resource "cloudflare_content_scanning" "this" {
  zone_id = var.zone_id
  value   = "enabled"
}

# Client-side security: allow scripts only from places you trust. It starts by reporting, not blocking.
resource "cloudflare_page_shield_policy" "checkout" {
  zone_id     = var.zone_id
  description = "Scripts allowed on the checkout page"
  expression  = "starts_with(http.request.uri.path, \"/checkout\")"
  action      = "log"
  enabled     = true
  value       = "script-src 'self' https://js.example.com"
}
