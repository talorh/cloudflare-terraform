resource "cloudflare_notification_policy_webhooks" "alerts" {
  account_id = var.account_id
  name       = "Alert receiver"
  url        = var.alert_webhook_url
  secret     = var.alert_webhook_secret
}

resource "cloudflare_notification_policy" "http_ddos" {
  account_id  = var.account_id
  name        = "HTTP DDoS attack"
  description = "Tell the on-call team when Cloudflare mitigates an HTTP DDoS attack."
  alert_type  = "dos_attack_l7"
  enabled     = true

  mechanisms = {
    email    = [{ id = var.alert_email }]
    webhooks = [{ id = cloudflare_notification_policy_webhooks.alerts.id }]
  }
}

resource "cloudflare_notification_policy" "certificate_expiry" {
  account_id  = var.account_id
  name        = "Access certificate expiry"
  description = "Warn before an Access mutual TLS certificate expires."
  alert_type  = "access_custom_certificate_expiration_type"
  enabled     = true

  mechanisms = {
    email = [{ id = var.alert_email }]
  }
}
