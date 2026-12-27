resource "cloudflare_ruleset" "redirects" {
  zone_id     = var.zone_id
  name        = "Redirects"
  description = "Single redirects."
  kind        = "zone"
  phase       = "http_request_dynamic_redirect"

  rules = [{
    ref         = "apex_to_www"
    description = "Send the bare domain to www"
    expression  = "(http.host eq \"${var.domain}\")"
    action      = "redirect"
    action_parameters = {
      from_value = {
        status_code           = 301
        preserve_query_string = true
        target_url = {
          expression = "concat(\"https://www.${var.domain}\", http.request.uri.path)"
        }
      }
    }
  }]
}

# Bulk redirects suit long lists of fixed addresses.
resource "cloudflare_list" "campaigns" {
  account_id  = var.account_id
  name        = "campaign_redirects"
  description = "Marketing addresses."
  kind        = "redirect"

  items = [for source, target in var.campaign_redirects : {
    redirect = {
      source_url  = source
      target_url  = target
      status_code = 302
    }
  }]
}

resource "cloudflare_ruleset" "bulk_redirects" {
  account_id  = var.account_id
  name        = "Bulk redirects"
  description = "Uses the campaign list."
  kind        = "root"
  phase       = "http_request_redirect"

  rules = [{
    ref         = "campaigns"
    description = "Marketing campaigns"
    expression  = "http.request.full_uri in $campaign_redirects"
    action      = "redirect"
    action_parameters = {
      from_list = {
        name = cloudflare_list.campaigns.name
        key  = "http.request.full_uri"
      }
    }
  }]
}
