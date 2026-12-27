resource "cloudflare_zero_trust_access_infrastructure_target" "database" {
  account_id = var.account_id
  hostname   = "db-1"
  ip         = { ipv4 = { ip_addr = "10.10.0.10" } }
}

# Infrastructure apps keep their policies inside the app. Reusable policies don't work here.
resource "cloudflare_zero_trust_access_application" "servers" {
  account_id = var.account_id
  name       = "Servers"
  type       = "infrastructure"

  target_criteria = [{
    port     = 22
    protocol = "SSH"
    include = {
      target_attributes = { hostname = [cloudflare_zero_trust_access_infrastructure_target.database.hostname] }
    }
  }]

  policies = [{
    name             = "Staff as the deploy user"
    decision         = "allow"
    include          = [{ group = { id = cloudflare_zero_trust_access_group.staff.id } }]
    connection_rules = { ssh = { usernames = ["deploy"] } }
  }]
}
