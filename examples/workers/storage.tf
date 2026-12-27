resource "cloudflare_workers_kv_namespace" "cache" {
  account_id = var.account_id
  title      = "accounts-cache"

  lifecycle {
    prevent_destroy = true
  }
}

# Good for a little configuration. Applications should write their own data.
resource "cloudflare_workers_kv" "maintenance_mode" {
  account_id   = var.account_id
  namespace_id = cloudflare_workers_kv_namespace.cache.id
  key_name     = "maintenance_mode"
  value        = "off"
}

resource "cloudflare_d1_database" "accounts" {
  account_id            = var.account_id
  name                  = "accounts"
  primary_location_hint = "oc"
  read_replication      = { mode = "disabled" }

  lifecycle {
    prevent_destroy = true
  }
}

resource "cloudflare_hyperdrive_config" "accounts" {
  account_id = var.account_id
  name       = "accounts-postgres"

  origin = {
    scheme   = "postgres"
    host     = var.database.host
    port     = 5432
    database = var.database.name
    user     = var.database.user
    password = var.database_password
  }

  caching = { disabled = true }
}

resource "cloudflare_secrets_store" "this" {
  account_id = var.account_id
  name       = "shared"

  lifecycle {
    prevent_destroy = true
  }
}

resource "cloudflare_secrets_store_secret" "payment_api_key" {
  account_id = var.account_id
  store_id   = cloudflare_secrets_store.this.id
  name       = "payment-api-key"
  value      = var.payment_api_key
  scopes     = ["workers"]
  comment    = "Used by accounts-api"
}
