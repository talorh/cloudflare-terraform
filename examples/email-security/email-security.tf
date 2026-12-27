resource "cloudflare_email_security_domain" "this" {
  account_id             = var.account_id
  domain                 = var.domain
  allowed_delivery_modes = ["DIRECT"]
  drop_dispositions      = ["MALICIOUS", "SPAM"]
  ip_restrictions        = var.upstream_mail_ranges
  regions                = ["GLOBAL"]
  transport              = var.mail_host
  lookback_hops          = 1
  require_tls_inbound    = true
  require_tls_outbound   = true
}

resource "cloudflare_email_security_impersonation_registry" "people" {
  for_each = var.protected_people

  account_id     = var.account_id
  name           = each.value.name
  email          = each.value.email
  is_email_regex = false
}

resource "cloudflare_email_security_block_sender" "known_bad" {
  account_id   = var.account_id
  pattern      = "phishing.example"
  pattern_type = "DOMAIN"
  is_regex     = false
  comments     = "Reported by the security team"
}

# Keep this list short. Mail that matches skips checks.
resource "cloudflare_email_security_allow_policy" "payroll_provider" {
  account_id           = var.account_id
  pattern              = "payroll.example"
  pattern_type         = "DOMAIN"
  is_regex             = false
  is_acceptable_sender = true
  is_exempt_recipient  = false
  is_trusted_sender    = false
  verify_sender        = true
  comments             = "Bulk payslips look like spam"
}

# Stops warnings about a partner whose domain is new or looks like yours.
resource "cloudflare_email_security_trusted_domains" "partner" {
  account_id    = var.account_id
  pattern       = "example-partner.com"
  is_regex      = false
  is_recent     = true
  is_similarity = true
  comments      = "Joint venture"
}
