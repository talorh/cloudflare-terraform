output "turnstile_site_key" {
  description = "Public key for the page. Read the secret from the dashboard, and keep it in your vault."
  value       = cloudflare_turnstile_widget.login.sitekey
}
