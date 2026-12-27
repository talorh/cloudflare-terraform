resource "cloudflare_schema_validation_schemas" "accounts" {
  zone_id            = var.zone_id
  name               = "accounts-api"
  kind               = "openapi_v3"
  source             = file("${path.module}/openapi.yaml")
  validation_enabled = true
}

# Start with log for the zone, then block one operation at a time.
resource "cloudflare_schema_validation_settings" "zone" {
  zone_id                              = var.zone_id
  validation_default_mitigation_action = "log"
}

resource "cloudflare_schema_validation_operation_settings" "get_account" {
  zone_id           = var.zone_id
  operation_id      = cloudflare_api_shield_operation.get_account.id
  mitigation_action = "block"
}
