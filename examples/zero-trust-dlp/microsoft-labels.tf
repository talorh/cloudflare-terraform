resource "cloudflare_zero_trust_dlp_integration_entry" "purview_label" {
  count = var.purview_entry_id == null ? 0 : 1

  account_id = var.account_id
  entry_id   = var.purview_entry_id
  enabled    = true
}
