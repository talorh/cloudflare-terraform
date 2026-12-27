# The token comes from `terraform login`, or from TFE_TOKEN. Never write it here.
provider "tfe" {
  organization = var.organization
}
