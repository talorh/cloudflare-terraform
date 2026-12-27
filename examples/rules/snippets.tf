resource "cloudflare_snippet" "request_id" {
  zone_id      = var.zone_id
  snippet_name = "add_request_id"
  metadata     = { main_module = "main.js" }

  files = [{
    name    = "main.js"
    content = file("${path.module}/snippets/request-id.js")
  }]
}

resource "cloudflare_snippet_rules" "this" {
  zone_id = var.zone_id

  rules = [{
    description  = "Add a request ID to API calls"
    expression   = "(http.host eq \"api.${var.domain}\")"
    snippet_name = cloudflare_snippet.request_id.snippet_name
    enabled      = true
  }]
}
