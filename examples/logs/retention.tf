# Search logs inside Cloudflare, without sending them anywhere.
resource "cloudflare_log_explorer_dataset" "http_requests" {
  zone_id             = var.zone_id
  dataset             = "http_requests"
  enabled             = true
  deletion_protection = true
}

# Logpull is the older way to fetch logs. Prefer Logpush for anything new.
resource "cloudflare_logpull_retention" "this" {
  zone_id = var.zone_id
  flag    = true
}
