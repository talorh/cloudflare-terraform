resource "cloudflare_zone_tracing" "this" {
  zone_id        = cloudflare_zone.this.id
  enabled        = true
  persist        = true
  sampling_ratio = 0.01
}

# The first matching rule sets the sample rate.
resource "cloudflare_zone_tracing_rules" "this" {
  zone_id = cloudflare_zone.this.id

  rules = [{
    description       = "Trace every payment request"
    expression        = "starts_with(http.request.uri.path, \"/payments/\")"
    enabled           = true
    action            = "set_trace_settings"
    action_parameters = { sampling_ratio = 1 }
  }]
}
