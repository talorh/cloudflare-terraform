# Tells Cloudflare what identifies one caller, which powers session-based detections.
resource "cloudflare_api_shield" "this" {
  zone_id = var.zone_id

  auth_id_characteristics = [{
    name = "authorization"
    type = "header"
  }]
}

resource "cloudflare_api_shield_operation" "get_account" {
  zone_id  = var.zone_id
  host     = "api.${var.domain}"
  method   = "GET"
  endpoint = "/v1/accounts/{var1}"
}
