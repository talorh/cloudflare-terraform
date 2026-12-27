# Splits a Worker into three parts: the Worker, its versions and what is live. Use this to release in steps.
resource "cloudflare_worker" "site" {
  account_id = var.account_id
  name       = "site"

  subdomain = {
    enabled          = false
    previews_enabled = false
  }

  observability = { enabled = true }
}

resource "cloudflare_worker_version" "current" {
  account_id         = var.account_id
  worker_id          = cloudflare_worker.site.id
  main_module        = "worker.js"
  compatibility_date = "2026-12-01"

  modules = [{
    name         = "worker.js"
    content_type = "application/javascript+module"
    content_file = "${path.module}/src/worker.js"
  }]

  # Keeps the old version until the new one is live.
  lifecycle {
    create_before_destroy = true
  }
}

# To release in steps, list two versions here with percentages that add up to 100.
resource "cloudflare_workers_deployment" "live" {
  account_id  = var.account_id
  script_name = cloudflare_worker.site.name
  strategy    = "percentage"

  versions = [{
    version_id = cloudflare_worker_version.current.id
    percentage = 100
  }]
}
