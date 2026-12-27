# Step 1: Cloudflare writes a token to your bucket. Read it there, then set logpush_ownership_token.
resource "cloudflare_logpush_ownership_challenge" "zone" {
  zone_id          = var.zone_id
  destination_conf = var.logpush_destination
}

# Step 2: set create_jobs = true.
resource "cloudflare_logpush_job" "http_requests" {
  count = var.create_jobs ? 1 : 0

  zone_id             = var.zone_id
  name                = "http-requests"
  dataset             = "http_requests"
  destination_conf    = var.logpush_destination
  ownership_challenge = var.logpush_ownership_token
  enabled             = true

  output_options = {
    output_type      = "ndjson"
    timestamp_format = "rfc3339"
    field_names = [
      "EdgeStartTimestamp",
      "RayID",
      "ClientIP",
      "ClientRequestHost",
      "ClientRequestMethod",
      "ClientRequestURI",
      "EdgeResponseStatus",
      "OriginResponseStatus",
      "SecurityAction",
      "SecurityRuleID",
      # These two show which connections used post-quantum key exchange: look for X25519MLKEM768.
      "ClientTLSKeyExchangeGroup",
      "OriginTLSKeyExchangeGroup",
    ]
  }
}

resource "cloudflare_logpush_job" "audit_logs" {
  count = var.create_jobs ? 1 : 0

  account_id          = var.account_id
  name                = "audit-logs"
  dataset             = "audit_logs_v2"
  destination_conf    = var.logpush_destination
  ownership_challenge = var.logpush_ownership_token
  enabled             = true
}

# Adds request and response headers to the HTTP request logs.
resource "cloudflare_ruleset" "custom_log_fields" {
  zone_id     = var.zone_id
  name        = "Custom log fields"
  description = "Extra headers to log."
  kind        = "zone"
  phase       = "http_log_custom_fields"

  rules = [{
    ref         = "log_headers"
    description = "Log the correlation ID and cache header"
    expression  = "true"
    action      = "log_custom_field"
    action_parameters = {
      request_fields  = [{ name = "x-correlation-id" }]
      response_fields = [{ name = "cache-control" }]
    }
  }]
}
