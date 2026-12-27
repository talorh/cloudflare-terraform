# Puts Cloudflare in front of name servers you run yourself.
resource "cloudflare_dns_firewall" "authoritative" {
  account_id             = var.account_id
  name                   = "authoritative-dns"
  upstream_ips           = var.upstream_resolver_ips
  deprecate_any_requests = true
  ecs_fallback           = false
  minimum_cache_ttl      = 60
  maximum_cache_ttl      = 900
  negative_cache_ttl     = 900
  ratelimit              = 600
  retries                = 2

  attack_mitigation = {
    enabled                      = true
    only_when_upstream_unhealthy = true
  }
}
