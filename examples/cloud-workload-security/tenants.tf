# Tells policies which account belongs where, so a rule can treat production differently.
resource "cloudflare_zero_trust_cws_tenant_structure" "cloudflare" {
  account_id  = var.account_id
  name        = "company"
  application = "cloudflare"
  import_path = "tenant.cloudflare.company"
}

resource "cloudflare_zero_trust_cws_tenant_structure_node" "organization" {
  account_id   = var.account_id
  structure_id = cloudflare_zero_trust_cws_tenant_structure.cloudflare.id
  native_id    = var.organization_id
  node_kind    = "org"
  name         = "Example"
}

resource "cloudflare_zero_trust_cws_tenant_structure_node" "production" {
  account_id   = var.account_id
  structure_id = cloudflare_zero_trust_cws_tenant_structure.cloudflare.id
  native_id    = var.account_id
  node_kind    = "account"
  name         = "Production"
  parent       = cloudflare_zero_trust_cws_tenant_structure_node.organization.native_id
}
