# Write a WAF ruleset once, in this account, and share it with the others. Recipients can't edit it.
resource "cloudflare_ruleset" "group_baseline" {
  account_id  = var.account_id
  name        = "Group baseline"
  description = "Rules every business unit gets."
  kind        = "custom"
  phase       = "http_request_firewall_custom"

  rules = [{
    ref         = "block_dotfiles"
    description = "Block requests for hidden files"
    expression  = "(http.request.uri.path contains \"/.git/\") or (http.request.uri.path contains \"/.env\")"
    action      = "block"
  }]
}

resource "cloudflare_share" "group_baseline" {
  account_id = var.account_id
  name       = "Group WAF baseline"
}

resource "cloudflare_share_resource" "group_baseline" {
  account_id          = var.account_id
  share_id            = cloudflare_share.group_baseline.id
  resource_account_id = var.account_id
  resource_id         = cloudflare_ruleset.group_baseline.id
  resource_type       = "custom-ruleset"
  meta                = jsonencode({})
}

resource "cloudflare_share_recipient" "business_units" {
  for_each = var.recipient_account_ids

  account_id           = var.account_id
  share_id             = cloudflare_share.group_baseline.id
  recipient_account_id = each.value
}
