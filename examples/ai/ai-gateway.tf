# One place to log, limit and check every call your apps make to AI models.
resource "cloudflare_ai_gateway" "this" {
  account_id                 = var.account_id
  id                         = "production"
  authentication             = true
  collect_logs               = true
  cache_ttl                  = 0
  cache_invalidate_on_update = true
  rate_limiting_interval     = 60
  rate_limiting_limit        = 1000
  rate_limiting_technique    = "sliding"
}

resource "cloudflare_ai_gateway_dynamic_routing" "support" {
  account_id = var.account_id
  gateway_id = cloudflare_ai_gateway.this.id
  name       = "support"

  elements = [
    {
      id      = "start"
      type    = "start"
      outputs = { next = { element_id = "main_model" } }
    },
    {
      id   = "main_model"
      type = "model"
      properties = {
        ai_gateway_dynamic_routing_provider = "workers-ai"
        model                               = "@cf/meta/llama-3.3-70b-instruct-fp8-fast"
        retries                             = 1
        timeout                             = 20000
      }
      outputs = {
        success  = { element_id = "end" }
        fallback = { element_id = "end" }
      }
    },
    {
      id      = "end"
      type    = "end"
      outputs = {}
    },
  ]
}
