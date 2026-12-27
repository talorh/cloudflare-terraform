# These two resources need the Global API key and email, not an API token. See this folder's README.
resource "cloudflare_organization" "this" {
  name = var.organization_name

  lifecycle {
    prevent_destroy = true
  }
}

resource "cloudflare_organization_profile" "this" {
  organization_id   = cloudflare_organization.this.id
  business_name     = var.business_details.name
  business_email    = var.business_details.email
  business_phone    = var.business_details.phone
  business_address  = var.business_details.address
  external_metadata = jsonencode({ managed_by = "terraform" })
}
