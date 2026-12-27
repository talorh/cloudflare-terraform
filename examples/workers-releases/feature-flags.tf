resource "cloudflare_flagship_app" "site" {
  account_id = var.account_id
  name       = "site"
}

resource "cloudflare_flagship_flag" "new_checkout" {
  account_id        = var.account_id
  app_id            = cloudflare_flagship_app.site.id
  key               = "new-checkout"
  description       = "New checkout, on for staff only"
  enabled           = true
  default_variation = "off"

  variations = {
    on  = true
    off = false
  }

  rules = [{
    priority        = 1
    serve_variation = "on"
    conditions = [{
      attribute = "email"
      operator  = "ends_with"
      value     = jsonencode("@example.com")
    }]
  }]
}
