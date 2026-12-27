resource "cloudflare_dns_zone_transfers_tsig" "shared" {
  account_id = var.account_id
  name       = "transfer.${var.domain}."
  algo       = "hmac-sha512."
  secret     = var.tsig_secret
}

resource "cloudflare_dns_zone_transfers_peer" "on_premises" {
  account_id  = var.account_id
  name        = "on-premises"
  ip          = var.primary_server_ip
  port        = 53
  ixfr_enable = true
  tsig_id     = cloudflare_dns_zone_transfers_tsig.shared.id
}

resource "cloudflare_dns_zone_transfers_acl" "on_premises" {
  account_id = var.account_id
  name       = "on-premises"
  ip_range   = "${var.primary_server_ip}/32"
}

# Cloudflare as secondary: your servers stay in charge and Cloudflare copies from them.
resource "cloudflare_dns_zone_transfers_incoming" "secondary" {
  zone_id              = var.secondary_zone_id
  name                 = "${var.secondary_domain}."
  auto_refresh_seconds = 86400
  peers                = [cloudflare_dns_zone_transfers_peer.on_premises.id]
}

# Cloudflare as primary: other providers copy from Cloudflare.
resource "cloudflare_dns_zone_transfers_outgoing" "primary" {
  zone_id = var.zone_id
  name    = "${var.domain}."
  peers   = [cloudflare_dns_zone_transfers_peer.on_premises.id]
}
