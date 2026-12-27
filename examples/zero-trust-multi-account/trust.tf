# Lets one account accept people and devices that another account in your organisation has checked.
resource "cloudflare_zero_trust_organization_trust_settings" "this" {
  account_id                         = var.account_id
  grant_trust_to_all_accounts_in_org = false
  trusting_accounts                  = var.trusted_account_ids
}
