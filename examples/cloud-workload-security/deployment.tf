resource "cloudflare_zero_trust_cws_basic_auth_credential" "pipeline" {
  account_id = var.account_id
  username   = "pipeline"
}

resource "cloudflare_zero_trust_cws_basic_auth_secret" "pipeline" {
  account_id    = var.account_id
  credential_id = cloudflare_zero_trust_cws_basic_auth_credential.pipeline.id
  password      = var.proxy_password
}

resource "cloudflare_zero_trust_cws_domain_acl" "cloud_apis" {
  account_id     = var.account_id
  name           = "cloud-apis"
  default_action = "BLOCK"

  entries = [
    { domain = "api.cloudflare.com", action = "ALLOW" },
    { domain = "registry.terraform.io", action = "ALLOW" },
    { domain = "releases.hashicorp.com", action = "ALLOW" },
  ]
}

# Settings for a group of proxies. Run the proxy next to your pipeline.
resource "cloudflare_zero_trust_cws_deployment" "pipeline" {
  account_id                = var.account_id
  name                      = "pipeline"
  description               = "Proxy for the Terraform pipeline"
  default_mode              = "ALLOW"
  on_error_action           = "BLOCK"
  basic_auth_credential_ids = [cloudflare_zero_trust_cws_basic_auth_credential.pipeline.id]
  policy_set_ids            = [cloudflare_zero_trust_cws_policy_set.guardrails.id]
  domain_acl_id             = cloudflare_zero_trust_cws_domain_acl.cloud_apis.id
}
