resource "cloudflare_zero_trust_access_group" "staff" {
  account_id = var.account_id
  name       = "Staff"

  include = [{
    azure_ad = {
      id                   = var.staff_group_id
      identity_provider_id = cloudflare_zero_trust_access_identity_provider.entra.id
    }
  }]
}

# Reusable policies: write the rule once, then attach it to many applications.
resource "cloudflare_zero_trust_access_policy" "staff" {
  account_id       = var.account_id
  name             = "Staff with a security key"
  decision         = "allow"
  session_duration = "12h"

  include = [{ group = { id = cloudflare_zero_trust_access_group.staff.id } }]
  require = [{ auth_method = { auth_method = "hwk" } }]
}

resource "cloudflare_zero_trust_access_policy" "deployments" {
  account_id = var.account_id
  name       = "Deployment pipeline"
  decision   = "non_identity"
  include    = [{ service_token = { token_id = cloudflare_zero_trust_access_service_token.deployments.id } }]
}

# The client secret is stored in state.
resource "cloudflare_zero_trust_access_service_token" "deployments" {
  account_id = var.account_id
  name       = "deployment-pipeline"
  duration   = "8760h"

  lifecycle {
    create_before_destroy = true
  }
}
