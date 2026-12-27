# Custom lists belong to the account, so every zone can use them.
resource "cloudflare_list" "office" {
  account_id  = var.account_id
  name        = "office_networks"
  description = "Networks our staff work from."
  kind        = "ip"
}

# Manage items here or in the list's own items argument, never both.
resource "cloudflare_list_item" "office" {
  for_each = var.office_ranges

  account_id = var.account_id
  list_id    = cloudflare_list.office.id
  ip         = each.value
  comment    = "Managed by Terraform"
}
