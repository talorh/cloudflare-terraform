resource "cloudflare_account" "this" {
  name = var.account_name

  settings = {
    enforce_twofactor = true
  }

  lifecycle {
    prevent_destroy = true
  }
}

# Finds problems such as exposed origins and dangling DNS records across the account.
resource "cloudflare_security_insights_configuration" "this" {
  account_id    = var.account_id
  scans_enabled = true
}
