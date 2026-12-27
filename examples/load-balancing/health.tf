# Watches one address without a load balancer.
resource "cloudflare_healthcheck" "branch_office" {
  zone_id           = var.zone_id
  name              = "branch-office"
  description       = "Branch office web server"
  address           = "branch.${var.domain}"
  type              = "HTTPS"
  interval          = 60
  retries           = 2
  timeout           = 5
  check_regions     = ["OC"]
  consecutive_fails = 2

  http_config = {
    method         = "GET"
    path           = "/healthz"
    port           = 443
    expected_codes = ["200"]
  }
}

resource "cloudflare_notification_policy" "pool_health" {
  account_id  = var.account_id
  name        = "Load balancer pool health"
  description = "Tell the network team when a pool changes state."
  alert_type  = "load_balancing_health_alert"
  enabled     = true

  mechanisms = {
    email = [{ id = var.alert_email }]
  }

  filters = {
    pool_id    = [for pool in cloudflare_load_balancer_pool.data_centres : pool.id]
    new_health = ["Unhealthy", "Healthy"]
  }
}
