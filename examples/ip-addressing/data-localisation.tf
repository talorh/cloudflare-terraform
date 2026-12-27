# Regional Services: decrypt and inspect this hostname only inside one region.
resource "cloudflare_regional_hostname" "payments" {
  zone_id    = var.zone_id
  hostname   = "payments.${var.domain}"
  region_key = var.region_key
}

# The same, for part of your own prefix.
resource "cloudflare_dls_prefix_binding" "payments" {
  account_id = var.account_id
  prefix_id  = cloudflare_byo_ip_prefix.this.id
  cidr       = cidrsubnet(var.prefix, 1, 1)
  region_key = var.region_key
}
