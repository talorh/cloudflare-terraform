resource "cloudflare_ruleset" "url_rewrites" {
  zone_id     = var.zone_id
  name        = "URL rewrites"
  description = "Changes the path the origin sees."
  kind        = "zone"
  phase       = "http_request_transform"

  rules = [{
    ref         = "old_blog_path"
    description = "Serve the old blog address from the new path"
    expression  = "starts_with(http.request.uri.path, \"/blog/\")"
    action      = "rewrite"
    action_parameters = {
      uri = {
        path = { expression = "regex_replace(http.request.uri.path, \"^/blog/\", \"/news/\")" }
      }
    }
  }]
}

resource "cloudflare_ruleset" "request_headers" {
  zone_id     = var.zone_id
  name        = "Request headers"
  description = "Headers sent to the origin."
  kind        = "zone"
  phase       = "http_request_late_transform"

  rules = [{
    ref         = "bot_score_header"
    description = "Tell the origin the bot score"
    expression  = "true"
    action      = "rewrite"
    action_parameters = {
      headers = {
        "X-Bot-Score" = { operation = "set", expression = "to_string(cf.bot_management.score)" }
      }
    }
  }]
}

resource "cloudflare_ruleset" "response_headers" {
  zone_id     = var.zone_id
  name        = "Response headers"
  description = "Headers sent to the browser."
  kind        = "zone"
  phase       = "http_response_headers_transform"

  rules = [{
    ref         = "security_headers"
    description = "Add a security header and hide what the origin runs on"
    expression  = "true"
    action      = "rewrite"
    action_parameters = {
      headers = {
        "Content-Security-Policy" = { operation = "set", value = "frame-ancestors 'none'" }
        "X-Powered-By"            = { operation = "remove" }
      }
    }
  }]
}
