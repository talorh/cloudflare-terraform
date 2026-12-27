resource "cloudflare_load_balancer_monitor" "https" {
  account_id     = var.account_id
  description    = "App health page"
  type           = "https"
  method         = "GET"
  path           = "/healthz"
  expected_codes = "2xx"
  interval       = 60
  retries        = 2
  timeout        = 5

  header = {
    Host = [var.domain]
  }
}

resource "cloudflare_load_balancer_monitor" "database" {
  account_id  = var.account_id
  description = "Database port"
  type        = "tcp"
  port        = 5432
  interval    = 60
  retries     = 2
  timeout     = 5
}

# Enterprise: judge a pool on several checks at once.
resource "cloudflare_load_balancer_monitor_group" "app" {
  account_id  = var.account_id
  description = "The app must be up. The database is watched only."

  members = [
    {
      monitor_id      = cloudflare_load_balancer_monitor.https.id
      enabled         = true
      monitoring_only = false
      must_be_healthy = true
    },
    {
      monitor_id      = cloudflare_load_balancer_monitor.database.id
      enabled         = true
      monitoring_only = true
      must_be_healthy = false
    },
  ]
}

resource "cloudflare_load_balancer_pool" "data_centres" {
  for_each = var.data_centres

  account_id      = var.account_id
  name            = each.key
  description     = "Origins in ${each.key}"
  enabled         = true
  minimum_origins = 1
  monitor_group   = cloudflare_load_balancer_monitor_group.app.id
  check_regions   = [each.value.region]

  origins = [{
    name    = "${each.key}-1"
    address = each.value.address
    enabled = true
    weight  = 1
    header  = { host = [var.domain] }
  }]
}

resource "cloudflare_load_balancer" "app" {
  zone_id         = var.zone_id
  name            = "app.${var.domain}"
  description     = "Sydney first, Melbourne if Sydney is down."
  proxied         = true
  steering_policy = "off"
  default_pools   = [for name in ["sydney", "melbourne"] : cloudflare_load_balancer_pool.data_centres[name].id]
  fallback_pool   = cloudflare_load_balancer_pool.data_centres["melbourne"].id

  session_affinity     = "cookie"
  session_affinity_ttl = 1800

  adaptive_routing = {
    failover_across_pools = true
  }
}
