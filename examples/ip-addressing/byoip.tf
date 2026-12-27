# Bring your own IPs. Your account team has to validate the prefix and letter of authority first.
resource "cloudflare_byo_ip_prefix" "this" {
  account_id            = var.account_id
  cidr                  = var.prefix
  asn                   = var.prefix_asn
  description           = "Customer-facing services"
  delegate_loa_creation = true

  lifecycle {
    prevent_destroy = true
  }
}

# Chooses which of your addresses a zone uses.
resource "cloudflare_address_map" "web" {
  account_id  = var.account_id
  description = "Web addresses"
  enabled     = true
  default_sni = var.domain
  ips         = [cidrhost(var.prefix, 10), cidrhost(var.prefix, 11)]

  memberships = [{
    kind       = "zone"
    identifier = var.zone_id
  }]
}
