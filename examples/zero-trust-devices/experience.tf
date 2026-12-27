# Digital experience tests run on the device, so you see what staff see.
resource "cloudflare_zero_trust_dex_test" "intranet" {
  account_id      = var.account_id
  name            = "Intranet loads"
  description     = "Opens the intranet every 30 minutes"
  enabled         = true
  interval        = "0h30m0s"
  target_policies = [{ id = cloudflare_zero_trust_device_custom_profile.contractors.id }]

  data = {
    kind   = "http"
    method = "GET"
    host   = "https://intranet.example.com"
  }
}

resource "cloudflare_zero_trust_dex_rule" "contractors" {
  account_id  = var.account_id
  name        = "Contractors"
  description = "Devices on the contractor profile"
  match       = "group_policy_id == \"${cloudflare_zero_trust_device_custom_profile.contractors.id}\""
}
