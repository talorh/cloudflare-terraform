# The zone, its DNS records, and secure defaults for TLS, DNSSEC and HSTS.
module "zone" {
  source = "../../../../../modules/zone-baseline"

  account_id    = var.account_id
  domain        = var.domain
  managed_rules = var.managed_rules
  records       = var.records

  post_quantum_origin = var.post_quantum_origin
}
