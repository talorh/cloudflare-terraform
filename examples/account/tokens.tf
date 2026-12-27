# WARNING: Terraform stores the value of every token it creates in state. For production, create tokens in
# the dashboard and keep them in your vault. See docs/security.md.
resource "cloudflare_account_token" "read_only" {
  account_id = var.account_id
  name       = "terraform-plan-read-only"
  expires_on = "2027-12-31T00:00:00Z"

  policies = [{
    effect            = "allow"
    permission_groups = [for id in var.token_permission_ids : { id = id }]
    resources         = jsonencode({ "com.cloudflare.api.account.${var.account_id}" = "*" })
  }]
}

# The same, owned by a person instead of the account. Prefer the account token for automation.
resource "cloudflare_api_token" "personal" {
  name       = "terraform-laptop-read-only"
  expires_on = "2027-12-31T00:00:00Z"

  policies = [{
    effect            = "allow"
    permission_groups = [for id in var.token_permission_ids : { id = id }]
    resources         = jsonencode({ "com.cloudflare.api.account.${var.account_id}" = "*" })
  }]
}

# Lets another application ask people to sign in with Cloudflare.
resource "cloudflare_oauth_client" "portal" {
  account_id                 = var.account_id
  client_name                = "Internal developer portal"
  grant_types                = ["authorization_code", "refresh_token"]
  redirect_uris              = ["https://portal.${var.sso_domain}/oauth/callback"]
  response_types             = ["code"]
  scopes                     = ["account:read"]
  token_endpoint_auth_method = "client_secret_basic"
}
