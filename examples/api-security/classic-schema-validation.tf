# Default action for schemas uploaded with the first version of schema validation. New setups don't need it.
resource "cloudflare_api_shield_schema_validation_settings" "classic" {
  zone_id                              = var.zone_id
  validation_default_mitigation_action = "none"
}
