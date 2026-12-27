# Cloudflare Network Firewall (Magic Firewall) filters packets before they reach your network.
resource "cloudflare_ruleset" "network_firewall" {
  account_id  = var.account_id
  name        = "Network firewall"
  description = "Packet filtering for the protected prefix."
  kind        = "root"
  phase       = "magic_transit"

  rules = [
    {
      ref         = "allow_https"
      description = "Allow HTTPS to the protected prefix"
      expression  = "(tcp.dstport in {443}) and (ip.dst in {${var.protected_prefix}})"
      action      = "skip"
      action_parameters = {
        ruleset = "current"
      }
    },
    {
      ref         = "block_the_rest"
      description = "Block everything else to the protected prefix"
      expression  = "(ip.dst in {${var.protected_prefix}})"
      action      = "block"
    },
  ]
}

resource "cloudflare_ruleset" "network_ddos" {
  account_id  = var.account_id
  name        = "Network DDoS overrides"
  description = "Tunes the network DDoS protection that is always on."
  kind        = "root"
  phase       = "ddos_l4"

  rules = [{
    ref         = "network_ddos_override"
    description = "Keep the default sensitivity"
    expression  = "ip.dst in {${var.protected_prefix}}"
    action      = "execute"
    action_parameters = {
      id        = "3b64149bfa6e4220bbbc2bd6db589552"
      overrides = { sensitivity_level = "default" }
    }
  }]
}
