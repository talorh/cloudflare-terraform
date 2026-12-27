# Relays calls for people behind a strict firewall. The key is stored in state.
resource "cloudflare_calls_turn_app" "video" {
  account_id = var.account_id
  name       = "video-calls"
}

resource "cloudflare_web3_hostname" "ipfs" {
  zone_id     = var.zone_id
  name        = "ipfs.${var.domain}"
  target      = "ipfs"
  description = "IPFS gateway"
  dnslink     = "/ipns/onboarding.ipfs.cloudflare.com"
}
