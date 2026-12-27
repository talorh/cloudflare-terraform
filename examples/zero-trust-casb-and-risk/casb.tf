# CASB scans cloud and SaaS accounts for risky settings.
resource "cloudflare_zero_trust_casb_integration" "aws" {
  account_id = var.account_id
  name       = "AWS production"
  paused     = false

  aws = {
    aws_iam_role = {
      role_arn    = var.aws_role.role_arn
      external_id = var.aws_role.external_id
    }
  }
}

resource "cloudflare_zero_trust_casb_finding_type" "disabled_users" {
  account_id                  = var.account_id
  name                        = "Disabled users"
  description                 = "Accounts that are turned off but still there"
  severity                    = "Low"
  asset_vendor                = "GOOGLE_WORKSPACE"
  asset_class                 = "GoogleWorkspaceUser"
  applies_to_all_integrations = true
  expression                  = file("${path.module}/rego/disabled-users.rego")
}

resource "cloudflare_zero_trust_casb_webhook" "security_team" {
  account_id          = var.account_id
  label               = "Security team"
  destination_url     = "https://hooks.example.com/casb"
  authentication_type = "HMAC-Signing"
  signing_secret      = var.webhook_signing_secret
  status              = "enabled"
}

resource "cloudflare_zero_trust_casb_policy" "tell_security" {
  account_id                  = var.account_id
  display_name                = "Tell the security team"
  description                 = "Sends each new finding to the security team"
  enabled                     = true
  finding_type_id             = cloudflare_zero_trust_casb_finding_type.disabled_users.id
  applies_to_all_integrations = true

  actions = {
    webhook_configs = [{ webhook_config_id = cloudflare_zero_trust_casb_webhook.security_team.id }]
  }
}
