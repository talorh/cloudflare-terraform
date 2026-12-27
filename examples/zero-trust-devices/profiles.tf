resource "cloudflare_zero_trust_device_settings" "this" {
  account_id                            = var.account_id
  gateway_proxy_enabled                 = true
  gateway_udp_proxy_enabled             = true
  root_certificate_installation_enabled = true
  use_zt_virtual_ip                     = true
}

# Applies to every device that no custom profile matches.
resource "cloudflare_zero_trust_device_default_profile" "this" {
  account_id         = var.account_id
  allow_mode_switch  = false
  allow_updates      = false
  allowed_to_leave   = false
  switch_locked      = true
  auto_connect       = 60
  captive_portal     = 180
  tunnel_protocol    = "masque" # WireGuard has no post-quantum key exchange.
  exclude_office_ips = true
  service_mode_v2    = { mode = "warp" }
  support_url        = "https://servicedesk.example.com"
  exclude            = [{ address = "192.168.0.0/16", description = "Home networks" }]
}

resource "cloudflare_zero_trust_device_default_profile_local_domain_fallback" "this" {
  account_id = var.account_id

  domains = [{
    suffix      = "internal.example"
    description = "Internal names"
    dns_server  = ["10.10.0.53"]
  }]
}

resource "cloudflare_zero_trust_device_default_profile_certificates" "this" {
  zone_id = var.zone_id
  enabled = true
}

resource "cloudflare_zero_trust_device_custom_profile" "contractors" {
  account_id       = var.account_id
  name             = "Contractors"
  description      = "Only sends company traffic through Cloudflare"
  enabled          = true
  precedence       = 100
  match            = "any(identity.groups.name[*] in {\"Contractors\"})"
  allowed_to_leave = false
  tunnel_protocol  = "masque"
  service_mode_v2  = { mode = "warp" }
  include          = [{ address = "10.10.0.0/16", description = "Production network" }]
}

resource "cloudflare_zero_trust_device_custom_profile_local_domain_fallback" "contractors" {
  account_id = var.account_id
  policy_id  = cloudflare_zero_trust_device_custom_profile.contractors.id

  domains = [{
    suffix     = "internal.example"
    dns_server = ["10.10.0.53"]
  }]
}

resource "cloudflare_zero_trust_device_managed_networks" "office" {
  account_id = var.account_id
  name       = "Office"
  type       = "tls"

  config = {
    tls_sockaddr = var.office_beacon.address
    sha256       = var.office_beacon.sha256
  }
}

resource "cloudflare_zero_trust_device_subnet" "contractors" {
  account_id = var.account_id
  name       = "contractors"
  network    = "100.120.0.0/16"
  comment    = "Lets firewalls tell contractors apart"
}

resource "cloudflare_zero_trust_device_ip_profile" "contractors" {
  account_id  = var.account_id
  name        = "contractors"
  description = "Contractors get their own address range"
  match       = "any(identity.groups.name[*] in {\"Contractors\"})"
  precedence  = 100
  subnet_id   = cloudflare_zero_trust_device_subnet.contractors.id
  enabled     = true
}

# Updates a few devices first, then the rest.
resource "cloudflare_zero_trust_device_deployment_groups" "early" {
  account_id = var.account_id
  name       = "Early updates"
  policy_ids = [cloudflare_zero_trust_device_custom_profile.contractors.id]

  version_config = [{
    target_environment = "windows"
    version            = var.client_version
  }]
}
