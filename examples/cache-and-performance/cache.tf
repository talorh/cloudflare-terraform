resource "cloudflare_ruleset" "cache" {
  zone_id     = var.zone_id
  name        = "Cache rules"
  description = "What to cache, and for how long."
  kind        = "zone"
  phase       = "http_request_cache_settings"

  # Every matching rule applies, and a later rule wins. Keep the bypass rule last.
  rules = [
    {
      ref         = "static_files"
      description = "Cache static files for a day"
      expression  = "starts_with(http.request.uri.path, \"/static/\")"
      action      = "set_cache_settings"
      action_parameters = {
        cache = true
        edge_ttl = {
          mode    = "override_origin"
          default = 86400
        }
        browser_ttl   = { mode = "respect_origin" }
        cache_reserve = { eligible = true, minimum_file_size = 1024 }
      }
    },
    {
      ref               = "never_cache_private"
      description       = "Never cache pages for signed-in customers"
      expression        = "starts_with(http.request.uri.path, \"/account/\") or (http.cookie contains \"session=\")"
      action            = "set_cache_settings"
      action_parameters = { cache = false }
    },
  ]
}

# Smart Tiered Cache. The next resource turns tiered caching on, and this one picks the best upper tier.
resource "cloudflare_tiered_cache" "smart" {
  zone_id = var.zone_id
  value   = "on"
}

resource "cloudflare_argo_tiered_caching" "this" {
  zone_id = var.zone_id
  value   = "on"
}

resource "cloudflare_regional_tiered_cache" "this" {
  zone_id = var.zone_id
  value   = "on"
}

# Keeps cacheable files in long-term storage. Billed by use.
resource "cloudflare_zone_cache_reserve" "this" {
  zone_id = var.zone_id
  value   = "on"
}

# Serves AVIF or WebP to browsers that accept them, when the origin offers them.
resource "cloudflare_zone_cache_variants" "this" {
  zone_id = var.zone_id

  value = {
    jpeg = ["image/avif", "image/webp"]
    jpg  = ["image/avif", "image/webp"]
    png  = ["image/avif", "image/webp"]
  }
}

# Tells tiered cache which cloud region the origin is in, so it picks a close upper tier.
resource "cloudflare_origin_cloud_region" "primary" {
  zone_id   = var.zone_id
  origin_ip = var.origin_ip
  vendor    = "aws"
  region    = "ap-southeast-2"
}
