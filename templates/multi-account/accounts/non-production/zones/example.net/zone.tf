# Owned by the network team: the zone, its DNS records and its TLS settings.
module "zone" {
  source = "../../../../../../modules/zone-baseline"

  account_id    = var.account_id
  domain        = var.domain
  managed_rules = var.managed_rules
  zone_hold     = true
  records       = var.records

  post_quantum_origin = var.post_quantum_origin
}
