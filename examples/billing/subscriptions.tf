# WARNING: applying this folder can change what you are charged.
# Enterprise plans follow your contract. Ask your account team before you change them here.

resource "cloudflare_account_subscription" "add_on" {
  account_id = var.account_id
  frequency  = "monthly"

  rate_plan = {
    id    = var.account_rate_plan
    scope = "account"
  }

  lifecycle {
    prevent_destroy = true
  }
}

resource "cloudflare_zone_subscription" "plan" {
  zone_id   = var.zone_id
  frequency = "monthly"

  rate_plan = {
    id    = var.zone_rate_plan
    scope = "zone"
  }

  lifecycle {
    prevent_destroy = true
  }
}
