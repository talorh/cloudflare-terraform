# Decides which behaviour raises a person's risk score.
resource "cloudflare_zero_trust_risk_behavior" "this" {
  account_id = var.account_id

  behaviors = {
    imp_travel = { enabled = true, risk_level = "high" }
    high_dlp   = { enabled = true, risk_level = "medium" }
    malware    = { enabled = true, risk_level = "high" }
  }
}

resource "cloudflare_zero_trust_risk_scoring_integration" "okta" {
  account_id       = var.account_id
  integration_type = "Okta"
  tenant_url       = var.okta_tenant_url
  active           = true
}
