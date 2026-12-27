# Sends mail from Workers. Use a subdomain, so its reputation stays apart from your staff mail.
resource "cloudflare_email_sending_subdomain" "notifications" {
  zone_id                    = var.zone_id
  name                       = "notifications.${var.domain}"
  drop_suppressed_recipients = true
}
