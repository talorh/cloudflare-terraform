# The appliance has to be on your account before you can add it here.
resource "cloudflare_magic_transit_connector" "branch" {
  account_id                      = var.account_id
  device                          = { serial_number = var.connector_serial }
  activated                       = true
  notes                           = "Parramatta branch"
  timezone                        = "Australia/Sydney"
  interrupt_window_hour_of_day    = 2
  interrupt_window_duration_hours = 2
}

resource "cloudflare_magic_transit_site" "branch" {
  account_id   = var.account_id
  name         = "parramatta"
  description  = "Parramatta branch"
  connector_id = cloudflare_magic_transit_connector.branch.id
  ha_mode      = false
  location     = { lat = "-33.8150", lon = "151.0011" }
}

resource "cloudflare_magic_transit_site_wan" "internet" {
  account_id = var.account_id
  site_id    = cloudflare_magic_transit_site.branch.id
  name       = "internet"
  physport   = 1
  vlan_tag   = 0
  priority   = 0
}

resource "cloudflare_magic_transit_site_lan" "staff" {
  account_id = var.account_id
  site_id    = cloudflare_magic_transit_site.branch.id
  name       = "staff"
  physport   = 2
  vlan_tag   = 10

  static_addressing = {
    address = "10.20.10.1/24"
    dhcp_server = {
      dhcp_pool_start = "10.20.10.50"
      dhcp_pool_end   = "10.20.10.200"
      dns_servers     = ["10.20.10.1"]
    }
  }
}

resource "cloudflare_magic_transit_site_lan" "printers" {
  account_id        = var.account_id
  site_id           = cloudflare_magic_transit_site.branch.id
  name              = "printers"
  physport          = 2
  vlan_tag          = 20
  static_addressing = { address = "10.20.20.1/24" }
}

# Traffic between LANs is blocked unless a rule like this allows it.
resource "cloudflare_magic_transit_site_acl" "staff_to_printers" {
  account_id      = var.account_id
  site_id         = cloudflare_magic_transit_site.branch.id
  name            = "staff-to-printers"
  description     = "Staff can print"
  forward_locally = true
  protocols       = ["tcp"]

  lan_1 = { lan_id = cloudflare_magic_transit_site_lan.staff.id }
  lan_2 = { lan_id = cloudflare_magic_transit_site_lan.printers.id, ports = [631, 9100] }
}

# Groups tunnels and other connections under one place on the network map.
resource "cloudflare_magic_transit_cf1_site" "sydney" {
  account_id = var.account_id

  body = [{
    name        = "sydney"
    description = "Sydney data centre"
    location    = { name = "Sydney", lat = -33.8688, long = 151.2093 }
  }]
}
