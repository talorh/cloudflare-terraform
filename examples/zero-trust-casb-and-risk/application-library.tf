data "cloudflare_zero_trust_resource_library_categories" "all" {
  account_id = var.account_id
}

# Adds an app of your own to the library, so reports and rules can name it.
resource "cloudflare_zero_trust_resource_library_application" "ledger" {
  count = var.application_category == null ? 0 : 1

  account_id     = var.account_id
  name           = "Ledger"
  human_id       = "ledger"
  category_id    = one([for category in data.cloudflare_zero_trust_resource_library_categories.all.result : category.id if category.name == var.application_category])
  hostnames      = ["ledger.internal.example"]
  port_protocols = ["tcp/443"]
}
