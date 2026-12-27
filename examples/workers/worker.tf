# Terraform suits small Workers and the things around them. If a team deploys its Worker with cf or
# Wrangler, manage only the storage and routes here. Two tools deploying one Worker overwrite each other.
resource "cloudflare_workers_script" "api" {
  account_id          = var.account_id
  script_name         = "accounts-api"
  main_module         = "api.js"
  content_file        = "${path.module}/src/api.js"
  content_sha256      = filesha256("${path.module}/src/api.js")
  compatibility_date  = "2026-12-01"
  compatibility_flags = ["nodejs_compat"]

  bindings = [
    { name = "CACHE", type = "kv_namespace", namespace_id = cloudflare_workers_kv_namespace.cache.id },
    { name = "DB", type = "d1", id = cloudflare_d1_database.accounts.id },
    { name = "JOBS", type = "queue", queue_name = cloudflare_queue.jobs.queue_name },
    { name = "POSTGRES", type = "hyperdrive", id = cloudflare_hyperdrive_config.accounts.id },
    {
      name        = "PAYMENT_API_KEY"
      type        = "secrets_store_secret"
      store_id    = cloudflare_secrets_store.this.id
      secret_name = cloudflare_secrets_store_secret.payment_api_key.name
    },
  ]

  observability = {
    enabled = true
    logs = {
      enabled         = true
      invocation_logs = true
    }
  }
}

# Turn off the public workers.dev address, which skips your zone's WAF rules.
resource "cloudflare_workers_script_subdomain" "api" {
  account_id       = var.account_id
  script_name      = cloudflare_workers_script.api.script_name
  enabled          = false
  previews_enabled = false
}

resource "cloudflare_workers_custom_domain" "api" {
  account_id = var.account_id
  zone_id    = var.zone_id
  hostname   = "api.${var.domain}"
  service    = cloudflare_workers_script.api.script_name
}

# A route puts the Worker in front of a path on a site that already exists.
resource "cloudflare_workers_route" "accounts" {
  zone_id = var.zone_id
  pattern = "www.${var.domain}/accounts/*"
  script  = cloudflare_workers_script.api.script_name
}

resource "cloudflare_workers_cron_trigger" "nightly" {
  account_id  = var.account_id
  script_name = cloudflare_workers_script.api.script_name
  schedules   = [{ cron = "0 15 * * *" }]
}

resource "cloudflare_workflow" "statements" {
  account_id    = var.account_id
  workflow_name = "statements"
  script_name   = cloudflare_workers_script.api.script_name
  class_name    = "StatementWorkflow"
}
