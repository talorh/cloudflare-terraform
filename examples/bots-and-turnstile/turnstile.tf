resource "cloudflare_turnstile_widget" "login" {
  account_id      = var.account_id
  name            = "Sign-in form"
  domains         = [var.domain]
  mode            = "managed"
  clearance_level = "no_clearance"
}
