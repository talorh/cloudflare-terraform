# Who counts as staff. Applications refer to this group, so a change here reaches all of them.
resource "cloudflare_zero_trust_access_group" "staff" {
  account_id = var.account_id
  name       = "Staff"
  include    = [{ email_domain = { domain = var.staff_domain } }]
}

# Use this policy in every internal application. See examples/zero-trust-access for the applications themselves.
resource "cloudflare_zero_trust_access_policy" "staff" {
  account_id       = var.account_id
  name             = "Staff with a second factor"
  decision         = "allow"
  session_duration = var.session_duration
  include          = [{ group = { id = cloudflare_zero_trust_access_group.staff.id } }]
  require          = [{ auth_method = { auth_method = "mfa" } }]
}
