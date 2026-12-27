# Blocks DNS lookups for known threats, for every device and network that uses Gateway.
# These are all the categories under "Security threats", as listed on 2026-12-27.
# Rules run lowest precedence first, and no two can share a number. Rules made in the dashboard use 1000, 2000 and so on.
resource "cloudflare_zero_trust_gateway_policy" "block_threats" {
  account_id  = var.account_id
  name        = "Block security threats"
  description = "Malware, phishing, command and control, and other security categories."
  action      = "block"
  enabled     = true
  precedence  = 500
  filters     = ["dns"]
  traffic     = "any(dns.security_category[*] in {68 80 83 117 131 134 151 153 175 176 178 187 188 191})"
}
