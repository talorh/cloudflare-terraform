resource "cloudflare_ruleset" "origin" {
  zone_id     = var.zone_id
  name        = "Origin rules"
  description = "Chooses where a request goes."
  kind        = "zone"
  phase       = "http_request_origin"

  rules = [{
    ref         = "api_port"
    description = "Send the API to port 8443"
    expression  = "(http.host eq \"api.${var.domain}\")"
    action      = "route"
    action_parameters = {
      origin = { port = 8443 }
    }
  }]
}

resource "cloudflare_ruleset" "config" {
  zone_id     = var.zone_id
  name        = "Configuration rules"
  description = "Changes zone settings for some requests."
  kind        = "zone"
  phase       = "http_config_settings"

  rules = [{
    ref         = "api_settings"
    description = "Turn off page features on the API"
    expression  = "(http.host eq \"api.${var.domain}\")"
    action      = "set_config"
    action_parameters = {
      email_obfuscation = false
      rocket_loader     = false
      ssl               = "strict"
    }
  }]
}

resource "cloudflare_ruleset" "compression" {
  zone_id     = var.zone_id
  name        = "Compression rules"
  description = "Chooses how responses are compressed."
  kind        = "zone"
  phase       = "http_response_compression"

  rules = [{
    ref         = "prefer_zstandard"
    description = "Use Zstandard, then Brotli, then Gzip"
    expression  = "(http.response.content_type.media_type eq \"text/html\")"
    action      = "compress_response"
    action_parameters = {
      algorithms = [{ name = "zstd" }, { name = "brotli" }, { name = "gzip" }]
    }
  }]
}

# Sends some paths straight to a storage bucket at another cloud provider.
resource "cloudflare_cloud_connector_rules" "assets" {
  zone_id = var.zone_id

  rules = [{
    description                    = "Images from S3"
    expression                     = "starts_with(http.request.uri.path, \"/images/\")"
    enabled                        = true
    cloud_connector_rules_provider = "aws_s3"
    parameters                     = { host = "example-images.s3.ap-southeast-2.amazonaws.com" }
  }]
}
